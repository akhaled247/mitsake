package frand

import "testing"

func TestSeedGlobalRestartsSequence(t *testing.T) {
	seed := make([]byte, 32)
	for i := range seed {
		seed[i] = byte(i)
	}
	SeedGlobal(seed)
	first := []float64{Float64(), Float64(), Float64()}
	SeedGlobal(seed)
	for i, want := range first {
		if got := Float64(); got != want {
			t.Fatalf("draw %d differs after reseed: got %.17g want %.17g", i, got, want)
		}
	}
}
