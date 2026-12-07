package main

import (
	"context"
	"encoding/json"
	"testing"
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

func TestBestplayMetricsJSONRequestedOnlyExactOne(t *testing.T) {
	cases := map[string]bool{
		"":     false,
		"0":    false,
		"true": false,
		"1":    true,
		" 1 ":  true,
		"json": false,
	}
	for value, want := range cases {
		got := bestplayMetricsJSONRequested(func(string) string { return value })
		if got != want {
			t.Fatalf("value %q: got %v want %v", value, got, want)
		}
	}
}

func TestFormatBestPlayMetricsJSONExactFields(t *testing.T) {
	nilPayload, err := formatBestPlayMetricsJSON(1_500_000, nil)
	if err != nil {
		t.Fatal(err)
	}
	if string(nilPayload) != `{"bestplay_elapsed_ns":1500000,"context_error":""}` {
		t.Fatalf("nil ctx payload = %s", nilPayload)
	}
	deadlinePayload, err := formatBestPlayMetricsJSON(0, context.DeadlineExceeded)
	if err != nil {
		t.Fatal(err)
	}
	if string(deadlinePayload) != `{"bestplay_elapsed_ns":0,"context_error":"context deadline exceeded"}` {
		t.Fatalf("deadline payload = %s", deadlinePayload)
	}
	var record map[string]any
	if err := json.Unmarshal(deadlinePayload, &record); err != nil {
		t.Fatal(err)
	}
	if len(record) != 2 {
		t.Fatalf("unexpected keys: %v", record)
	}
}
