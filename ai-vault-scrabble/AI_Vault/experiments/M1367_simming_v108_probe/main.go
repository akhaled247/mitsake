package main

import (
  "fmt"
  "os"
  "time"

  "github.com/domino14/macondo/automatic"
  "github.com/domino14/macondo/config"
  pb "github.com/domino14/macondo/gen/api/proto/macondo"
)

func main() {
  data := os.Getenv("M1367_DATA")
  zig := os.Getenv("M1367_ZIG")
  cfg := config.DefaultConfig()
  cfg.Set(config.ConfigDataPath, data)
  cfg.Set(config.ConfigZigEngine, zig)
  runner := automatic.NewGameRunner(nil, cfg)
  defer runner.Close()
  players := []automatic.AutomaticRunnerPlayer{{BotCode: pb.BotRequest_SIMMING_BOT}, {BotCode: pb.BotRequest_HASTY_BOT}}
  if err := runner.Init(players); err != nil { panic(err) }
  var seed [32]byte
  for i := range seed { seed[i] = byte(i * 7 + 3) }
  runner.StartGameWithSeed(0, seed)
  start := time.Now()
  if err := runner.PlayBestTurn(0, true); err != nil { panic(err) }
  elapsed := time.Since(start)
  game := runner.Game()
  events := len(game.History().Events)
  if events == 0 { panic("SIMMING emitted no game event") }
  fmt.Printf("M1367_SIMMING_OK elapsed_ms=%d events=%d scores=%d:%d data=%s\n", elapsed.Milliseconds(), events, game.PointsFor(0), game.PointsFor(1), data)
}
