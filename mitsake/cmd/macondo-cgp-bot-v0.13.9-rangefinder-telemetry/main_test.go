package main

import "testing"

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
