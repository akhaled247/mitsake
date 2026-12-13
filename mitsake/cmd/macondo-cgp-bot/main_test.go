package main

import (
	"context"
	"encoding/json"
	"testing"
)

func TestBestplayMetricsJSONRequestedOnlyExactOne(t *testing.T) {
	for value, want := range map[string]bool{
		"": false, "0": false, "true": false, "1": true, " 1 ": true,
	} {
		if got := bestplayMetricsJSONRequested(func(string) string { return value }); got != want {
			t.Errorf("value %q: got %v, want %v", value, got, want)
		}
	}
}

func TestFormatBestPlayMetricsJSON(t *testing.T) {
	payload, err := formatBestPlayMetricsJSON(1_500_000, nil)
	if err != nil {
		t.Fatal(err)
	}
	if string(payload) != `{"bestplay_elapsed_ns":1500000,"context_error":""}` {
		t.Fatalf("payload = %s", payload)
	}
	payload, err = formatBestPlayMetricsJSON(0, context.DeadlineExceeded)
	if err != nil {
		t.Fatal(err)
	}
	var record map[string]any
	if err := json.Unmarshal(payload, &record); err != nil {
		t.Fatal(err)
	}
	if record["context_error"] != context.DeadlineExceeded.Error() || record["bestplay_elapsed_ns"] != float64(0) {
		t.Fatalf("deadline metric = %v", record)
	}
}
