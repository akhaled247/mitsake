package main

import (
	"encoding/binary"
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"time"

	"github.com/domino14/macondo/ai/externalengine"
	"github.com/domino14/macondo/automatic"
	"github.com/domino14/macondo/config"
	"github.com/domino14/macondo/gcgio"
	pb "github.com/domino14/macondo/gen/api/proto/macondo"
	"github.com/rs/zerolog"
)

type Turn struct {
	GameIndex int     `json:"game_index"`
	Seed      uint64  `json:"seed"`
	TurnIndex int     `json:"turn_index"`
	Role      string  `json:"role"`
	ElapsedMS float64 `json:"elapsed_ms"`
	Scores    [2]int  `json:"scores"`
}

type Game struct {
	GameIndex     int     `json:"game_index"`
	ClusterSeed   uint64  `json:"cluster_seed"`
	SearchSeat    int     `json:"search_seat"`
	Scores        [2]int  `json:"scores"`
	SearchSpread  int     `json:"search_spread"`
	SearchOutcome int     `json:"search_outcome"`
	SearchTimeMS  float64 `json:"search_time_ms"`
	SimmingTimeMS float64 `json:"simming_time_ms"`
	Turns         int     `json:"turns"`
}

func mustOpen(path string) *os.File {
	f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0o600)
	if err != nil {
		panic(err)
	}
	return f
}

func encodeSeed(value uint64) [32]byte {
	var seed [32]byte
	binary.LittleEndian.PutUint64(seed[:8], value)
	for i := 8; i < len(seed); i++ {
		seed[i] = byte((value >> uint((i%8)*8)) + uint64(i*37))
	}
	return seed
}

func main() {
	dataPath := flag.String("data", "", "pinned Macondo data directory")
	zigPath := flag.String("zig", "", "pinned macondo-zig executable")
	pythonPath := flag.String("python", "", "Mitsake venv Python executable")
	bridgePath := flag.String("bridge", "", "M1194 persistent bridge client script")
	host := flag.String("host", "127.0.0.1", "loopback bridge host")
	port := flag.Int("port", 43871, "loopback bridge port")
	output := flag.String("output", "", "new output directory for a match run")
	baseSeed := flag.Uint64("base-seed", 0, "first official paired seed")
	games := flag.Int("games", 0, "even count; every adjacent pair shares a seed and swaps seats")
	candidates := flag.Int("candidates", 6, "Mitsake root candidate count")
	trials := flag.Int("trials", 4, "Mitsake rollout trials")
	simmingCap := flag.Int("simming-cap-ms", 2000, "Macondo SIMMING per-decision cap")
	validateOnly := flag.Bool("validate-only", false, "initialize the pinned engine and both player adapters without starting a game")
	flag.Parse()
	if *dataPath == "" || *zigPath == "" || *pythonPath == "" || *bridgePath == "" {
		panic("--data, --zig, --python, and --bridge are required")
	}
	if *host != "127.0.0.1" && *host != "localhost" && *host != "::1" {
		panic("bridge must use loopback")
	}
	if *candidates < 1 || *trials < 1 || *simmingCap < 1 {
		panic("candidate, trial, and SIMMING caps must be positive")
	}
	if !*validateOnly && (*games < 2 || *games%2 != 0 || *baseSeed == 0 || *output == "") {
		panic("a match requires --games even >=2, --base-seed, and --output")
	}
	zerolog.SetGlobalLevel(zerolog.WarnLevel)

	cfg := config.DefaultConfig()
	cfg.Set(config.ConfigDataPath, *dataPath)
	cfg.Set(config.ConfigZigEngine, *zigPath)
	runner := automatic.NewGameRunner(nil, cfg)
	defer runner.Close()
	clientArgs := []string{*bridgePath, "--host", *host, "--port", fmt.Sprint(*port),
		"--candidates", fmt.Sprint(*candidates), "--trials", fmt.Sprint(*trials)}
	players := []automatic.AutomaticRunnerPlayer{
		{BotCode: pb.BotRequest_SIMMING_BOT, SimStopCap: *simmingCap, SimPlayCap: 10000},
		{BotCode: pb.BotRequest_CUSTOM_BOT, ExternalEngine: &externalengine.Config{
			BinaryPath: *pythonPath, ExtraArgs: clientArgs,
		}},
	}
	if err := runner.Init(players); err != nil {
		panic(err)
	}
	if *validateOnly {
		fmt.Printf("M1368_VALIDATED version=v1.0.8 simming_cap_ms=%d search_candidates=%d search_trials=%d workers=1 data=%s\n",
			*simmingCap, *candidates, *trials, *dataPath)
		return
	}

	if err := os.MkdirAll(*output, 0o700); err != nil {
		panic(err)
	}
	turnsOut := mustOpen(filepath.Join(*output, "turns.jsonl"))
	defer turnsOut.Close()
	gamesOut := mustOpen(filepath.Join(*output, "games.jsonl"))
	defer gamesOut.Close()
	turnEncoder := json.NewEncoder(turnsOut)
	gameEncoder := json.NewEncoder(gamesOut)

	for gameIndex := 0; gameIndex < *games; gameIndex++ {
		seedValue := *baseSeed + uint64(gameIndex/2)
		runner.StartGameWithSeed(gameIndex, encodeSeed(seedValue))
		g := runner.Game()
		searchSeat := -1
		for seat := 0; seat < 2; seat++ {
			if runner.BotTypeFor(seat) == pb.BotRequest_CUSTOM_BOT {
				searchSeat = seat
			}
		}
		if searchSeat < 0 {
			panic("Mitsake custom engine seat not found")
		}
		var searchTime, simmingTime float64
		turnIndex := 0
		for g.Playing() != pb.PlayState_GAME_OVER {
			actor := g.PlayerOnTurn()
			role := "simming"
			if actor == searchSeat {
				role = "mitsake"
			}
			started := time.Now()
			if err := runner.PlayBestTurn(actor, true); err != nil {
				panic(fmt.Errorf("game %d turn %d: %w", gameIndex, turnIndex, err))
			}
			elapsed := float64(time.Since(started).Nanoseconds()) / 1e6
			if role == "mitsake" {
				searchTime += elapsed
			} else {
				simmingTime += elapsed
			}
			if err := turnEncoder.Encode(Turn{GameIndex: gameIndex, Seed: seedValue, TurnIndex: turnIndex,
				Role: role, ElapsedMS: elapsed, Scores: [2]int{g.PointsFor(0), g.PointsFor(1)}}); err != nil {
				panic(err)
			}
			if err := turnsOut.Sync(); err != nil {
				panic(err)
			}
			if turnIndex > 180 {
				panic("game exceeded 180 turns")
			}
			turnIndex++
		}
		scores := [2]int{g.PointsFor(0), g.PointsFor(1)}
		spread := scores[searchSeat] - scores[1-searchSeat]
		outcome := 0
		if spread > 0 {
			outcome = 1
		} else if spread < 0 {
			outcome = -1
		}
		result := Game{GameIndex: gameIndex, ClusterSeed: seedValue, SearchSeat: searchSeat,
			Scores: scores, SearchSpread: spread, SearchOutcome: outcome,
			SearchTimeMS: searchTime, SimmingTimeMS: simmingTime, Turns: turnIndex}
		if err := gameEncoder.Encode(result); err != nil {
			panic(err)
		}
		if err := gamesOut.Sync(); err != nil {
			panic(err)
		}
		gcg, err := gcgio.GameHistoryToGCG(g.History(), false)
		if err != nil {
			panic(err)
		}
		gcgPath := filepath.Join(*output, fmt.Sprintf("game-%02d.gcg", gameIndex))
		if err := os.WriteFile(gcgPath, []byte(gcg), 0o600); err != nil {
			panic(err)
		}
		fmt.Printf("M1368_GAME_DONE index=%d seed=%d search_seat=%d spread=%d search_ms=%.1f simming_ms=%.1f turns=%d\n",
			gameIndex, seedValue, searchSeat, spread, searchTime, simmingTime, turnIndex)
	}
}
