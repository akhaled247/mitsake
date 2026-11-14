# M-353: Public-rack reply-policy mixture — results

## Disposition

Reject the preregistered equity/score mixture for this cohort. The score-only component improved training likelihood slightly, but the selected mixture lost on all five held-out games versus the frozen M-314 equity-softmax baseline. The results do not support integrating this response policy or spending strength seeds on it. This is a model-likelihood finding for one Macondo configuration, not a Scrabble strength result.

## Frozen experiment and integrity

Used only M-352 replacement trace seeds `20266279-20266298`. Held-out games were fixed before fitting: `20266279`, `20266280`, `20266283`, `20266286`, and `20266290`; the other fifteen were training-only. Each eligible play reply used 16 M353-seeded public-consistent rack worlds, all legal actions, exact played-tile conditioning mass, and fixed `tau=3` in both policy components. No hidden Macondo rack was accessed and no M-310/M-314/M-350/M-301 rows entered the analysis.

The computation completed in 444.7 seconds: 221 replies scheduled, 203 evaluated (151 train, 52 held out), 18 preregistered exclusions (non-play or no following Mitsake rack), zero row errors, all five held-out games represented, no wall-cap hit. The output records hashes of the frozen input and script.

## Results

- Training selected `lambda=0.95`, just 5% weight on the score-only softmax. Summed training log likelihood was -1131.0026 nats, versus -1131.1388 at `lambda=1.0` across 151 replies.
- Held-out mean paired improvement over fixed equity-only `lambda=1.0`: **-0.00719 nats/reply**, game-cluster bootstrap 95% interval **[-0.01230, -0.00308]**.
- Held-out game deltas were all negative: seed 20266279 -0.00921 (11 replies), 20266280 -0.00265 (10), 20266283 -0.00512 (11), 20266286 -0.01666 (10), 20266290 -0.00232 (10). Zero of five held-out games improved.
- Preregistered support gate failed. Exact reports and per-reply probabilities are in `M-353_reply_policy_mixture.json`.

## Scientific interpretation

The preregistered claim was that one global mixture of immediate-score and static-equity softmax kernels would generalize better than the static-equity baseline. It did not: the near-boundary training optimum generalized negatively in every held-out game. This falsifies the fixed-`tau=3`, global-mixture recipe on these data, while leaving broader opponent-model identifiability unresolved. The small training gain followed by uniform held-out loss is consistent with overfitting the extra degree of freedom. Do not repeat the same mixture or tune its grid on these held-out games.

## Reproduction

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m353_reply_policy_mixture.py --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-353_reply_policy_mixture.json --wall-cap-seconds 7200
```

The JSON records input SHA-256 `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f` and executed script SHA-256 `5e6477f3a1f43d6b6c304aa0cb83280616bd53b0122cfca6ef381b6c67a5048a`.
