# Lightweight scientific handoff queue

This is a file-based, idempotent request/response protocol for Astra/support
work. It does not send messages or assume an authorized cross-session channel;
unless the owner explicitly establishes delivery, this directory is
owner-mediated and requests are not claimed delivered.

## Request fields

| Field | Required | Meaning |
| --- | --- | --- |
| `request_id` | yes | Unique stable ID (sanitized filename); repeat create is idempotent |
| `scientific_question` | yes | One concrete question |
| `required_operation` | yes | Retrieval, calculation, verification, implementation, etc. |
| `scope` | yes | IDs/families/files/date range and explicit exclusions |
| `acceptance_criteria` | yes | What makes the response usable |
| `priority` | yes | e.g. `high`, `normal`, `low` |
| `resource_restrictions` | auto default | Local deterministic tools only; no paid inference/plugins; preserve originals |
| `expected_output` | auto default | Concise evidence response with provenance |

States: `pending`, `running`, `completed`, `blocked`, `failed`.

## CLI

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
& $py docs\research\tools\scientific_support.py request-create `
  --request-id REQ-001 `
  --question "Which historical endgame mechanisms transferred to fresh confirmation and what failed?" `
  --operation "retrieve compact cards + original evidence references" `
  --scope "endgame_exact; recent M1400+ and historical consequential IDs; no engine edits" `
  --acceptance "traceable original refs; uncertainty and contradictions preserved; <=2k tokens" `
  --priority high

& $py docs\research\tools\scientific_support.py requests
& $py docs\research\tools\scientific_support.py request-show REQ-001

& $py docs\research\tools\scientific_support.py request-update REQ-001 `
  --status completed `
  --result "Concise result summary" `
  --uncertainty "Important uncertainty" `
  --verification "Structural checks passed; original refs inspected" `
  --artifact "docs/research/support/some_artifact.json"
```

## Response envelope

Completed/blocked/failed updates store `response` with: `status`,
`result_summary`, `uncertainty`, `verification_status`,
`evidence_references`, `artifact_location`. Keep responses concise and reference
external artifacts instead of pasting large evidence into chat/context. Do not
repeat unchanged-state notifications.
