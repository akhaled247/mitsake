# Luna and OpenCode role selection

Use this workflow at the start of each new Mitsake work cycle. Finish any active registered experiment under its existing protocol first. Luna operates this workflow directly.

1. Read the default model ID from `C:\GitHub\opencode-free-setup\config\opencode.json` and the current Luna model and effort from the thread. Use the OpenCode launcher to confirm availability.
2. Look up both releases on the public [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models) using the same Intelligence Index version. Match the effort where known. If an endpoint's effort is unknown, assign a winner only if all published scores for one release exceed all scores for the other. If the exact release mapping is uncertain, scores overlap, the scores tie, or the source is unavailable, keep the last verified assignment if it applies to the same models. Otherwise use Luna as manager. Record the model IDs, source, scores, and selection in the cycle report. Recheck each new cycle and whenever the configured model changes.
3. If OpenCode ranks higher, send it one short brief as manager. Luna implements and verifies its selected task. If Luna ranks higher, Luna selects and scopes the task and sends OpenCode a brief as implementer. Review and apply the returned patch locally, then verify it. Luna handles integration and existing project gates in both cases. Work sequentially with one OpenCode session at a time.
4. Keep the brief limited to cleared source snippets and generalized requirements. Exclude NWL23 data, restricted fixtures, racks, telemetry, credentials and private paths or content. The launcher runs in a temporary directory using only the brief as a file attachment, with tool permissions denied. Treat its output as a proposal. If the brief cannot safely include enough context, or the call fails, Luna completes the in-scope work locally and records the reason.

```powershell
.\luna-opencode.ps1 -Brief $clearedBrief -Manager OpenCode -Model 'opencode/deepseek-v4.1-flash-free'
```

Initial comparison on the [Artificial Analysis release comparison](https://artificialanalysis.ai/models/comparisons/gpt-6-luna-vs-deepseek-v4-1-flash) places DeepSeek V4.1 Flash 1214 at 36–38 and GPT-6 Luna at 9–24 across listed efforts. This supports OpenCode managing the initial cycle assuming its configured V4.1 Flash model serves the benchmarked 1214 release. Refresh the comparison as models change. Keep the current Luna model, the project constraints, and the adoption criteria in force.
