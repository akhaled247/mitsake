package main

import (
  "encoding/binary"
  "encoding/json"
  "flag"
  "fmt"
  "os"
  "time"

  "github.com/domino14/macondo/board"
  "github.com/domino14/macondo/config"
  "github.com/domino14/macondo/game"
  "github.com/domino14/macondo/move"
  pb "github.com/domino14/macondo/gen/api/proto/macondo"
  "github.com/domino14/macondo/siuengine"
)

type Turn struct {
  Index int `json:"index"`
  ElapsedMS float64 `json:"elapsed_ms"`
  Legal bool `json:"legal"`
}

func main() {
  data := flag.String("data", "", "Macondo v1.0.8 local data")
  zig := flag.String("zig", "", "Macondo v1.0.8 executable")
  capMS := flag.Int("cap-ms", 2050, "outer decision wall bound")
  rolloutCap := flag.Int("rollout-cap", 100, "SIMMING rollout-count cap")
  plies := flag.Int("plies", 40, "maximum development plies")
  seedValue := flag.Uint64("seed", 13690002, "fresh non-match development seed")
  flag.Parse()

  cfg := config.DefaultConfig()
  cfg.Set(config.ConfigDataPath, *data)
  rules, err := game.NewBasicGameRules(cfg, "NWL23", board.CrosswordGameLayout, "english", "")
  if err != nil { panic(err) }
  g, err := game.NewGame(rules, []*pb.PlayerInfo{{Nickname:"A"},{Nickname:"B"}})
  if err != nil { panic(err) }
  var seed [32]byte
  binary.LittleEndian.PutUint64(seed[:8], *seedValue)
  g.SeedBag(seed)
  g.StartGame()

  engine, err := siuengine.Start(*zig, siuengine.Options{DataPath:*data, Threads:1})
  if err != nil { panic(err) }
  defer engine.Close()
  for slot := 1; slot <= 2; slot++ {
    spec := fmt.Sprintf("autoplayer %d SimmingBot auto sim 1 endgame 1 peg 1 cap %d bestcap 10000", slot, *rolloutCap)
    if _, err := engine.Command(spec); err != nil { panic(err) }
  }
  engine.StopGrace = 50 * time.Millisecond
  limit := time.Duration(*capMS-150) * time.Millisecond
  turns := make([]Turn, 0, *plies)
  played := make([]*move.Move, 0, *plies)
  failure := ""
  for index := 0; index < *plies && g.Playing() != pb.PlayState_GAME_OVER; index++ {
    actor := g.PlayerOnTurn()
    started := time.Now()
    best, _, searchErr := engine.Search(g.RefereeCGP(), fmt.Sprintf("turn %d seed %d turn %d oppbingo %d", actor+1, *seedValue, g.Turn(), game.MLTurnsSinceLastOppBingo(played)), limit)
    if searchErr != nil {
      turns = append(turns, Turn{Index:index, ElapsedMS:float64(time.Since(started).Microseconds())/1000})
      failure = searchErr.Error()
      break
    }
    picked, parseErr := siuengine.MoveFromSIU(g, best)
    if parseErr != nil || picked == nil {
      turns = append(turns, Turn{Index:index, ElapsedMS:float64(time.Since(started).Microseconds())/1000})
      failure = "missing or unparsable move"
      break
    }
    if playErr := g.PlayMove(picked, true, 0); playErr != nil {
      turns = append(turns, Turn{Index:index, ElapsedMS:float64(time.Since(started).Microseconds())/1000})
      failure = playErr.Error()
      break
    }
    played = append(played, picked)
    turns = append(turns, Turn{Index:index, ElapsedMS:float64(time.Since(started).Microseconds())/1000, Legal:true})
  }
  maxMS := 0.0
  for _, row := range turns { if row.ElapsedMS > maxMS { maxMS = row.ElapsedMS } }
  naturalEnd := g.Playing() == pb.PlayState_GAME_OVER
  passed := failure == "" && (len(turns) == *plies || naturalEnd) && maxMS <= float64(*capMS)
  out := map[string]any{"stage":"clock_stop_probe","version":"v1.0.8","bot":"SIMMING_BOT policy","seed":*seedValue,"rollout_cap":*rolloutCap,"host_deadline_ms":*capMS,"stop_grace_ms":50,"requested_max_plies":*plies,"turns":turns,"turn_count":len(turns),"natural_end":naturalEnd,"max_turn_ms":maxMS,"passed":passed,"failure":failure,"outcomes":false}
  if err := json.NewEncoder(os.Stdout).Encode(out); err != nil { panic(err) }
}
