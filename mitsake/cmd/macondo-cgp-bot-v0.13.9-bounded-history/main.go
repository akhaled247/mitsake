// macondo-cgp-bot: one-shot BestPlay(bot) on a CGP snapshot (Macondo v0.13.8 API).
// Built against github.com/domino14/macondo v0.13.8; see docs/plan/macondo-cgp-bot.md.
package main

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/rs/zerolog"
	"lukechampine.com/frand"

	aibot "github.com/domino14/macondo/ai/bot"
	"github.com/domino14/macondo/cgp"
	"github.com/domino14/macondo/config"
	"github.com/domino14/macondo/game"
	"github.com/domino14/macondo/gcgio"
	pb "github.com/domino14/macondo/gen/api/proto/macondo"
	"github.com/domino14/macondo/turnplayer"
	"github.com/domino14/word-golib/tilemapping"
)

const defaultHardTimeLimitSec = 180

func main() {
	zerolog.SetGlobalLevel(zerolog.WarnLevel)
	if err := run(); err != nil {
		fmt.Fprintf(os.Stderr, "macondo-cgp-bot: %v\n", err)
		os.Exit(1)
	}
}

func run() error {
	macondoDir := strings.TrimSpace(os.Getenv("MACONDO_DIR"))
	if macondoDir == "" {
		macondoDir = "."
	}
	macondoDir, err := filepath.Abs(macondoDir)
	if err != nil {
		return err
	}

	cgpPath := strings.TrimSpace(os.Getenv("CGP_FILE"))
	if cgpPath == "" && len(os.Args) > 1 {
		cgpPath = os.Args[1]
	}
	if cgpPath == "" {
		return fmt.Errorf("CGP_FILE env or first argument required")
	}
	cgpBytes, err := os.ReadFile(cgpPath)
	if err != nil {
		return err
	}
	cgpstr := strings.TrimSpace(string(cgpBytes))

	seedText := strings.TrimSpace(os.Getenv("MACONDO_BOT_SEED"))
	var helperSeed [32]byte
	if seedText != "" {
		seedBytes, err := hex.DecodeString(seedText)
		if err != nil || len(seedBytes) != len(helperSeed) {
			return fmt.Errorf("MACONDO_BOT_SEED must be exactly 64 hex characters")
		}
		copy(helperSeed[:], seedBytes)
		// Seed before loading Macondo state: global frand draws may happen during
		// lexicon, hash-table, or bot initialization.
		frand.SeedGlobal(helperSeed[:])
	}

	botCodeStr := strings.TrimSpace(os.Getenv("MACONDO_BOT_CODE"))
	if botCodeStr == "" && len(os.Args) > 2 {
		botCodeStr = os.Args[2]
	}
	if botCodeStr == "" {
		botCodeStr = "HASTY_BOT"
	}
	botCode, ok := pb.BotRequest_BotCode_value[botCodeStr]
	if !ok {
		return fmt.Errorf("unknown MACONDO_BOT_CODE %q", botCodeStr)
	}

	cfg := &config.Config{}
	if err := cfg.Load(nil); err != nil {
		return fmt.Errorf("config load: %w", err)
	}
	cfg.AdjustRelativePaths(macondoDir)

	lex := lexiconFromCGP(cgpstr)
	if lex == "" {
		lex = cfg.GetString(config.ConfigDefaultLexicon)
	}
	if err := turnplayer.EnsureKWG(lex, cfg.WGLConfig()); err != nil {
		return fmt.Errorf("lexicon %s: %w", lex, err)
	}

	g, err := cgp.ParseCGP(cfg, cgpstr)
	if err != nil {
		return err
	}
	if len(os.Args) > 3 {
		history, err := gcgio.ParseGCG(cfg, os.Args[3])
		if err != nil {
			return fmt.Errorf("parse history: %w", err)
		}
		if history.Lexicon == "" {
			history.Lexicon = g.Game.LexiconName()
		}
		replayed, err := game.NewFromHistory(history, g.Game.Rules(), len(history.Events))
		if err != nil {
			return fmt.Errorf("replay history: %w", err)
		}
		// The target CGP omits the hidden opponent rack and counts those tiles
		// with the unseen pool. Return the replay's randomly drawn placeholder
		// rack to the bag before comparing or invoking the bot.
		replayed.ThrowRacksInFor(1 - replayed.PlayerOnTurn())
		if err := assertPublicStateParity(g.Game, replayed); err != nil {
			return fmt.Errorf("history/CGP parity: %w", err)
		}
		fmt.Printf("HISTORY_PARITY: PASS events=%d onturn=%d bag=%d\n", len(replayed.History().Events), replayed.PlayerOnTurn(), replayed.Bag().TilesRemaining())
		g.Game = replayed
		if strings.EqualFold(strings.TrimSpace(os.Getenv("MACONDO_BOT_VALIDATE_ONLY")), "true") {
			return nil
		}
	}
	if seedText != "" {
		bagMaterial := append(append([]byte(nil), helperSeed[:]...), []byte("macondo-bag-v1")...)
		bagSeed := sha256.Sum256(bagMaterial)
		g.Game.SeedBag(bagSeed)
	}

	hardTimeLimitSec := defaultHardTimeLimitSec
	if tsec := strings.TrimSpace(os.Getenv("MACONDO_BOT_TIMEOUT_SEC")); tsec != "" {
		if v, err := strconv.Atoi(tsec); err == nil && v > 0 {
			hardTimeLimitSec = v
		}
	}

	botTime := hardTimeLimitSec
	if tmr, ok := g.Opcodes["tmr"]; ok {
		tmrs := strings.Split(tmr, "/")
		if len(tmrs) > 0 {
			if ms, err := strconv.Atoi(tmrs[0]); err == nil && ms > 0 {
				botTime = ms / 1000
			}
		}
	}

	ourCount := int(g.RackFor(g.PlayerOnTurn()).NumTiles())
	unseen := g.Bag().TilesRemaining() + int(g.RackFor(g.NextPlayer()).NumTiles())
	actuallyInBag := max(unseen-game.RackTileLimit, 0)
	estimatedTurnsLeft := (float64(actuallyInBag)/2 + float64(ourCount)) / 4.25
	maxTime := min(float64(botTime-5)/estimatedTurnsLeft, float64(hardTimeLimitSec))
	if budgetText := strings.TrimSpace(os.Getenv("MACONDO_BOT_DECISION_TIMEOUT_SEC")); budgetText != "" {
		budgetSec, err := strconv.ParseFloat(budgetText, 64)
		if err != nil || budgetSec <= 0 {
			return fmt.Errorf("MACONDO_BOT_DECISION_TIMEOUT_SEC must be a positive number")
		}
		maxTime = min(budgetSec, float64(hardTimeLimitSec))
	}
	if maxTime < 1 {
		maxTime = 1
	}

	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(maxTime)*time.Second)
	defer cancel()

	simThreads := 0
	if threadText := strings.TrimSpace(os.Getenv("MACONDO_BOT_SIM_THREADS")); threadText != "" {
		threads, err := strconv.Atoi(threadText)
		if err != nil || threads < 1 {
			return fmt.Errorf("MACONDO_BOT_SIM_THREADS must be a positive integer")
		}
		simThreads = threads
	}
	inferenceOpts, err := readInferenceOptions(os.Getenv)
	if err != nil {
		return err
	}
	conf := &aibot.BotConfig{
		Config: *cfg, MinSimPlies: 5, SimThreads: simThreads, UseOppRacksInAnalysis: false,
		InferenceBudget:              inferenceOpts.budget,
		InferenceTau:                 inferenceOpts.tau,
		InferenceSimIters:            inferenceOpts.simIters,
		InferenceMaxEnumeratedLeaves: inferenceOpts.maxEnumeratedLeaves,
	}
	tp, err := aibot.NewBotTurnPlayerFromGame(g.Game, conf, pb.BotRequest_BotCode(botCode))
	if err != nil {
		return err
	}
	tp.SetBackupMode(game.InteractiveGameplayMode)
	tp.SetStateStackLength(1)
	tp.RecalculateBoard()

	bestPlayStarted := time.Now()
	m, err := tp.BestPlay(ctx)
	bestPlayElapsed := time.Since(bestPlayStarted)
	ctxErr := ""
	if ctx.Err() != nil {
		ctxErr = ctx.Err().Error()
	}
	metrics := struct {
		BestPlayElapsedNS int64                      `json:"bestplay_elapsed_ns"`
		ContextError      string                     `json:"context_error"`
		InferredRacks     int                        `json:"inferred_racks"`
		Inference         aibot.InferenceDiagnostics `json:"inference"`
		InferenceSettings inferenceOptions           `json:"inference_settings"`
		Details           string                     `json:"details"`
		TrueLeaveScore    map[string]any             `json:"true_leave_score,omitempty"`
	}{BestPlayElapsedNS: bestPlayElapsed.Nanoseconds(), ContextError: ctxErr,
		InferredRacks: tp.LastInferenceCount(), Inference: tp.LastInferenceDiagnostics(),
		InferenceSettings: inferenceOpts,
		Details:           tp.BestPlayDetails(ctx)}
	if trueLeave := strings.TrimSpace(os.Getenv("MACONDO_BOT_TRUE_LEAVE")); trueLeave != "" {
		leave, err := tilemapping.ToMachineLetters(trueLeave, tp.Game.Alphabet())
		if err != nil {
			return fmt.Errorf("parse diagnostic true leave: %w", err)
		}
		if score, ok := tp.ScoreLastInference(leave); ok {
			lift := any(score.LiftBits)
			if math.IsNaN(score.LiftBits) || math.IsInf(score.LiftBits, 0) {
				lift = nil
			}
			metrics.TrueLeaveScore = map[string]any{
				"posterior": score.Posterior, "prior": score.Prior, "lift_bits": lift,
				"rank": score.Rank, "leaves": score.Leaves, "measured": score.Measured,
				"in_posterior": score.InPosterior,
			}
		}
	}
	metricsJSON, _ := json.Marshal(metrics)
	fmt.Printf("METRICS_JSON:%s\n", metricsJSON)
	if err != nil {
		return err
	}
	desc := strings.TrimSpace(m.ShortDescription())
	fmt.Printf("PLAY: %s\n", desc)
	return nil
}

func assertPublicStateParity(snapshot, replayed *game.Game) error {
	if snapshot.PlayerOnTurn() != replayed.PlayerOnTurn() {
		return fmt.Errorf("on-turn mismatch: CGP=%d history=%d", snapshot.PlayerOnTurn(), replayed.PlayerOnTurn())
	}
	if snapshot.Bag().TilesRemaining() != replayed.Bag().TilesRemaining() {
		return fmt.Errorf("bag count mismatch: CGP=%d history=%d", snapshot.Bag().TilesRemaining(), replayed.Bag().TilesRemaining())
	}
	for player := 0; player < 2; player++ {
		if snapshot.PointsFor(player) != replayed.PointsFor(player) {
			return fmt.Errorf("score mismatch for player %d: CGP=%d history=%d", player, snapshot.PointsFor(player), replayed.PointsFor(player))
		}
	}
	for row := 0; row < 15; row++ {
		for col := 0; col < 15; col++ {
			if snapshot.Board().GetLetter(row, col) != replayed.Board().GetLetter(row, col) {
				return fmt.Errorf("board mismatch at (%d,%d)", row, col)
			}
		}
	}
	current := snapshot.RackFor(snapshot.PlayerOnTurn()).TilesOn()
	rebuilt := replayed.RackFor(replayed.PlayerOnTurn()).TilesOn()
	sort.Slice(current, func(i, j int) bool { return current[i] < current[j] })
	sort.Slice(rebuilt, func(i, j int) bool { return rebuilt[i] < rebuilt[j] })
	if len(current) != len(rebuilt) {
		return fmt.Errorf("current rack length mismatch: CGP=%d history=%d", len(current), len(rebuilt))
	}
	for i := range current {
		if current[i] != rebuilt[i] {
			return fmt.Errorf("current rack mismatch")
		}
	}
	if len(replayed.History().Events) == 0 {
		return fmt.Errorf("history has no events")
	}
	return nil
}

type inferenceOptions struct {
	budget              int     `json:"budget"`
	tau                 float64 `json:"tau"`
	simIters            int     `json:"sim_iters"`
	maxEnumeratedLeaves int     `json:"max_enumerated_leaves"`
}

func readInferenceOptions(getenv func(string) string) (inferenceOptions, error) {
	var opts inferenceOptions
	for name, target := range map[string]*int{
		"MACONDO_BOT_INFERENCE_BUDGET":                &opts.budget,
		"MACONDO_BOT_INFERENCE_SIM_ITERS":             &opts.simIters,
		"MACONDO_BOT_INFERENCE_MAX_ENUMERATED_LEAVES": &opts.maxEnumeratedLeaves,
	} {
		text := strings.TrimSpace(getenv(name))
		if text == "" {
			continue
		}
		value, err := strconv.Atoi(text)
		if err != nil || value < 0 {
			return inferenceOptions{}, fmt.Errorf("%s must be a nonnegative integer", name)
		}
		*target = value
	}
	tauText := strings.TrimSpace(getenv("MACONDO_BOT_INFERENCE_TAU"))
	if tauText != "" {
		value, err := strconv.ParseFloat(tauText, 64)
		if err != nil || value < 0 || math.IsNaN(value) || math.IsInf(value, 0) {
			return inferenceOptions{}, fmt.Errorf("MACONDO_BOT_INFERENCE_TAU must be a finite nonnegative number")
		}
		opts.tau = value
	}
	return opts, nil
}

func lexiconFromCGP(cgpstr string) string {
	fields := strings.Fields(cgpstr)
	if len(fields) < 5 {
		return ""
	}
	for _, op := range strings.Split(fields[4], ";") {
		op = strings.TrimSpace(op)
		parts := strings.SplitN(op, " ", 2)
		if len(parts) == 2 && parts[0] == "lex" {
			return strings.TrimSpace(parts[1])
		}
	}
	return ""
}
