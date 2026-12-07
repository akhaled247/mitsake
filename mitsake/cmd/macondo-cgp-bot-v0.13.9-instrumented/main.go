// macondo-cgp-bot: one-shot BestPlay(bot) on a CGP snapshot (Macondo v0.13.9 API).
// Built against github.com/domino14/macondo v0.13.9; see docs/plan/macondo-cgp-bot.md.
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
	"strconv"
	"strings"
	"time"

	"github.com/rs/zerolog"
	"lukechampine.com/frand"

	aibot "github.com/domino14/macondo/ai/bot"
	"github.com/domino14/macondo/cgp"
	"github.com/domino14/macondo/config"
	"github.com/domino14/macondo/game"
	pb "github.com/domino14/macondo/gen/api/proto/macondo"
	"github.com/domino14/macondo/turnplayer"
)

const (
	defaultHardTimeLimitSec   = 180
	bestplayMetricsJSONEnvKey = "MACONDO_BOT_BESTPLAY_METRICS_JSON"
)

func bestplayMetricsJSONRequested(getenv func(string) string) bool {
	return strings.TrimSpace(getenv(bestplayMetricsJSONEnvKey)) == "1"
}

func formatBestPlayMetricsJSON(elapsedNS int64, ctxErr error) ([]byte, error) {
	contextError := ""
	if ctxErr != nil {
		contextError = ctxErr.Error()
	}
	return json.Marshal(struct {
		BestPlayElapsedNS int64  `json:"bestplay_elapsed_ns"`
		ContextError      string `json:"context_error"`
	}{BestPlayElapsedNS: elapsedNS, ContextError: contextError})
}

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
		Config: *cfg, MinSimPlies: 5, SimThreads: simThreads, UseOppRacksInAnalysis: true,
		InferenceBudget:   inferenceOpts.budget,
		InferenceTau:      inferenceOpts.tau,
		InferenceSimIters: inferenceOpts.simIters,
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
	bestPlayContextErr := ctx.Err()
	fmt.Printf("METRICS: elapsed_ns=%d ctx_err=%v inferred=%d details=%q\n", bestPlayElapsed.Nanoseconds(), bestPlayContextErr, tp.LastInferenceCount(), tp.BestPlayDetails(ctx))
	if bestplayMetricsJSONRequested(os.Getenv) {
		payload, marshalErr := formatBestPlayMetricsJSON(bestPlayElapsed.Nanoseconds(), bestPlayContextErr)
		if marshalErr != nil {
			return marshalErr
		}
		fmt.Printf("METRICS_JSON:%s\n", payload)
	}
	if err != nil {
		return err
	}
	desc := strings.TrimSpace(m.ShortDescription())
	fmt.Printf("PLAY: %s\n", desc)
	return nil
}

type inferenceOptions struct {
	budget   int
	tau      float64
	simIters int
}

func readInferenceOptions(getenv func(string) string) (inferenceOptions, error) {
	var opts inferenceOptions
	for name, target := range map[string]*int{
		"MACONDO_BOT_INFERENCE_BUDGET":    &opts.budget,
		"MACONDO_BOT_INFERENCE_SIM_ITERS": &opts.simIters,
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
