# Session checkpoint — 2026-10-16 session 36 analyze field

## Delta

- Opponent score input on `analyze.html` stuck out of the sidebar. A number input's minimum width is about 220px, and the two score fields sit in a 380px sidebar.
- `.field input` and `.field select` now take the column width. `.score-row .field` can shrink (`min-width: 0`).

## Git

- Branch `main`, HEAD `4ee5c1e54821204ae6d306fb7bbf45caa061940d`. Dirty. No reset, commit, or push.

## Commands

- Headless Chrome, `http://127.0.0.1:8765/analyze.html`. Before the rule, `#score-b` right edge was 89px past `.sidebar` at 1280px wide. After, it sits 20px inside at 1280, 1000, 860, 720, and 480.

## Resume

No engine change. No match.
