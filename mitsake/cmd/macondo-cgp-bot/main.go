// macondo-cgp-bot: one-shot BestPlay(bot) on a CGP snapshot (Macondo v0.13.8 API).
// Built against github.com/domino14/macondo v0.13.8; see docs/plan/macondo-cgp-bot.md.
package main

import (
	"context"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"

	"github.com/rs/zerolog"

	aibot "github.com/domino14/macondo/ai/bot"
	"github.com/domino14/macondo/cgp"
	"github.com/domino14/macondo/config"
	"github.com/domino14/macondo/game"
	pb "github.com/domino14/macondo/gen/api/proto/macondo"
	"github.com/domino14/macondo/turnplayer"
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
	if maxTime < 1 {
		maxTime = 1
	}

	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(maxTime)*time.Second)
	defer cancel()

	conf := &aibot.BotConfig{Config: *cfg, MinSimPlies: 5, UseOppRacksInAnalysis: true}
	tp, err := aibot.NewBotTurnPlayerFromGame(g.Game, conf, pb.BotRequest_BotCode(botCode))
	if err != nil {
		return err
	}
	tp.SetBackupMode(game.InteractiveGameplayMode)
	tp.SetStateStackLength(1)
	tp.RecalculateBoard()

	m, err := tp.BestPlay(ctx)
	if err != nil {
		return err
	}
	desc := strings.TrimSpace(m.ShortDescription())
	fmt.Printf("PLAY: %s\n", desc)
	return nil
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
