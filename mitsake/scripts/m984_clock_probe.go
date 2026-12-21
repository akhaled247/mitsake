//go:build windows

// M-984 timer-resolution diagnostic; not part of the engine or production helper.
package main

import (
	"encoding/json"
	"fmt"
	"math"
	"runtime"
	"syscall"
	"time"
	"unsafe"
)

var (
	qpc = syscall.NewLazyDLL("kernel32.dll").NewProc("QueryPerformanceCounter")
	qpf = syscall.NewLazyDLL("kernel32.dll").NewProc("QueryPerformanceFrequency")
)

func counter(proc *syscall.LazyProc) int64 {
	var value int64
	r, _, err := proc.Call(uintptr(unsafe.Pointer(&value)))
	if r == 0 {
		panic(err)
	}
	return value
}

type result struct {
	GoVersion             string `json:"go_version"`
	WindowsGOARCH         string `json:"goarch"`
	QPCFrequencyHz        int64  `json:"qpc_frequency_hz"`
	Iterations            int    `json:"iterations"`
	GoSinceZeroCount      int    `json:"go_since_zero_count"`
	QPCZeroCount          int    `json:"qpc_zero_count"`
	GoSinceMinPositiveNS  int64  `json:"go_since_min_positive_ns"`
	QPCMinPositiveTicks   int64  `json:"qpc_min_positive_ticks"`
	QPCMinPositiveTimeNS  int64  `json:"qpc_min_positive_time_ns"`
	QPCMonotonic          bool   `json:"qpc_monotonic"`
	SleepTrials           int    `json:"sleep_trials"`
	SleepRequestedTotalNS int64  `json:"sleep_requested_total_ns"`
	SleepObservedTotalNS  int64  `json:"sleep_observed_total_ns"`
}

func main() {
	freq := counter(qpf)
	if freq <= 0 {
		panic("QueryPerformanceFrequency returned non-positive value")
	}
	const n = 100_000
	r := result{GoVersion: runtime.Version(), WindowsGOARCH: runtime.GOARCH,
		QPCFrequencyHz: freq, Iterations: n, GoSinceMinPositiveNS: math.MaxInt64,
		QPCMinPositiveTicks: math.MaxInt64, QPCMonotonic: true}
	for i := 0; i < n; i++ {
		started := time.Now()
		_ = i
		goNS := time.Since(started).Nanoseconds()
		if goNS == 0 {
			r.GoSinceZeroCount++
		} else if goNS > 0 && goNS < r.GoSinceMinPositiveNS {
			r.GoSinceMinPositiveNS = goNS
		}

		q0 := counter(qpc)
		_ = i
		q1 := counter(qpc)
		if q1 < q0 {
			r.QPCMonotonic = false
		}
		delta := q1 - q0
		if delta == 0 {
			r.QPCZeroCount++
		} else if delta > 0 && delta < r.QPCMinPositiveTicks {
			r.QPCMinPositiveTicks = delta
		}
	}
	if r.GoSinceMinPositiveNS == math.MaxInt64 {
		r.GoSinceMinPositiveNS = 0
	}
	if r.QPCMinPositiveTicks == math.MaxInt64 {
		r.QPCMinPositiveTicks = 0
	}
	r.QPCMinPositiveTimeNS = r.QPCMinPositiveTicks * 1_000_000_000 / freq
	const sleepTrials = 5
	const sleepEach = 10 * time.Millisecond
	sleepStart := counter(qpc)
	for i := 0; i < sleepTrials; i++ {
		time.Sleep(sleepEach)
	}
	sleepEnd := counter(qpc)
	r.SleepTrials = sleepTrials
	r.SleepRequestedTotalNS = int64(sleepTrials * sleepEach)
	r.SleepObservedTotalNS = (sleepEnd - sleepStart) * 1_000_000_000 / freq
	if r.GoSinceZeroCount > n || r.QPCZeroCount > n {
		panic("impossible zero count")
	}
	b, err := json.MarshalIndent(r, "", "  ")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(b))
}
