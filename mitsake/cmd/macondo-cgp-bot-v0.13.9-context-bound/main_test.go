package main

import (
	"context"
	"encoding/json"
	"testing"

	aibot "github.com/domino14/macondo/ai/bot"
	pb "github.com/domino14/macondo/gen/api/proto/macondo"
)

func TestReadInferenceOptionsDefaultsPreserveMacondoDefaults(t *testing.T) {
	got, err := readInferenceOptions(func(string) string { return "" })
	if err != nil {
		t.Fatal(err)
	}
	if got != (inferenceOptions{}) {
		t.Fatalf("defaults = %+v, want zero-value options", got)
	}
}

func TestReadInferenceOptionsValid(t *testing.T) {
	values := map[string]string{
		"MACONDO_BOT_INFERENCE_BUDGET":    "200",
		"MACONDO_BOT_INFERENCE_SIM_ITERS": "64",
		"MACONDO_BOT_INFERENCE_TAU":       "2.5",
	}
	got, err := readInferenceOptions(func(key string) string { return values[key] })
	if err != nil {
		t.Fatal(err)
	}
	if got.budget != 200 || got.simIters != 64 || got.tau != 2.5 {
		t.Fatalf("parsed options = %+v", got)
	}
}

func TestReadInferenceOptionsRejectsInvalidValues(t *testing.T) {
	for key, value := range map[string]string{
		"MACONDO_BOT_INFERENCE_BUDGET":    "-1",
		"MACONDO_BOT_INFERENCE_SIM_ITERS": "NaN",
		"MACONDO_BOT_INFERENCE_TAU":       "+Inf",
	} {
		t.Run(key, func(t *testing.T) {
			_, err := readInferenceOptions(func(candidate string) string {
				if candidate == key {
					return value
				}
				return ""
			})
			if err == nil {
				t.Fatalf("accepted %s=%q", key, value)
			}
		})
	}
}

func TestMarshalHelperMetricsRequiredContract(t *testing.T) {
	payload, err := marshalHelperMetrics(helperMetrics{
		BestPlayElapsedNS: 1_500_000,
		ContextError:      "",
		InferredRacks:     3,
		Details:           "simming",
	})
	if err != nil {
		t.Fatal(err)
	}
	var record map[string]any
	if err := json.Unmarshal(payload, &record); err != nil {
		t.Fatal(err)
	}
	elapsed, ok := record["bestplay_elapsed_ns"].(float64)
	if !ok || elapsed != 1_500_000 {
		t.Fatalf("bestplay_elapsed_ns = %v", record["bestplay_elapsed_ns"])
	}
	contextError, ok := record["context_error"].(string)
	if !ok || contextError != "" {
		t.Fatalf("context_error = %v", record["context_error"])
	}
	if _, present := record["inference"]; present {
		t.Fatalf("stock v0.13.9 metrics must omit inference diagnostics: %s", payload)
	}
	deadlinePayload, err := marshalHelperMetrics(helperMetrics{
		BestPlayElapsedNS: 0,
		ContextError:      context.DeadlineExceeded.Error(),
	})
	if err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(deadlinePayload, &record); err != nil {
		t.Fatal(err)
	}
	if record["context_error"] != "context deadline exceeded" {
		t.Fatalf("deadline context_error = %v", record["context_error"])
	}
}

func TestSimmingBotBestPlayPathCompilesAgainstStockMacondo(t *testing.T) {
	code, ok := pb.BotRequest_BotCode_value["SIMMING_BOT"]
	if !ok {
		t.Fatal("SIMMING_BOT missing from pinned macondo proto")
	}
	if pb.BotRequest_BotCode(code).String() != "SIMMING_BOT" {
		t.Fatalf("SIMMING_BOT code = %v", code)
	}
	var bestPlay = (*aibot.BotTurnPlayer).BestPlay
	var details = (*aibot.BotTurnPlayer).BestPlayDetails
	var inferred = (*aibot.BotTurnPlayer).LastInferenceCount
	var scoreLeave = (*aibot.BotTurnPlayer).ScoreLastInference
	if bestPlay == nil || details == nil || inferred == nil || scoreLeave == nil {
		t.Fatal("SIMMING BestPlay path APIs must remain bound")
	}
}
