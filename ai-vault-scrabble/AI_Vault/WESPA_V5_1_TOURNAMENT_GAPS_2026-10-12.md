# WESPA V5.1 tournament gaps

Date: 2026-10-12. Source read: [WESPA Rules Version 5.1](https://wespa.org/docs/Rules-V5.1.pdf) (Rules Committee, 14 November 2021). This note records what that PDF says. It does not implement challenge, clock, or resignation.

## Sourced facts

- Version on the fetched PDF: **5.1**, issued 14 November 2021. Not a 2024 edition.
- Rule 1.1: these rules override the box "Standard Rules" in Appendix 1. Games are one-on-one. **Two consecutive passes do not end the game** (1.1(b)(ii)). Appendix 1 still describes the double-pass ending; V5.1 wins.
- Rule 1.2 and Appendix 2: the official word source named in this PDF is **Collins Official SCRABBLE Words, 5th edition, 2019**, from 1 July 2019. The PDF does **not** name CSW24.
- Appendix 1 blank scoring matches the engine: a blank scores 0 on a letter premium; a word premium under a blank still multiplies the word.
- Rule 5.1.4 play-out and Rule 5.2 six zero scores match the engine's `wespa_double` / `transfer` and six-zero deduction. Successful challenges count as zero-score turns (5.2).
- Challenge is a procedure, not a pre-play filter:
  - After the timer is pressed, the opponent may challenge, call **hold**, or accept (3.10.1).
  - Acceptance is drawing a replacement tile onto the rack, unless the bag is empty (3.10.1(b)).
  - Hold warns the player not to draw (3.10.5). Courtesy draw is separate and must not mix with the old rack (3.10.6).
  - A stated challenge plus a stopped timer cannot be withdrawn (3.10.8). The challenged player may not concede before adjudication (3.10.8(c)).
  - Successful challenge: the player **takes the tiles back and loses the turn** (Appendix 1). Rule 3.10.13(a): that player loses the turn.
  - Unsuccessful challenge: the play stands. The penalty is **chosen by the tournament** (3.10.13(b)). Standard options include +5 per failed word (preferred international norm, added to the challenged player's score), +5 per turn, loss of turn (double challenge), free challenge, and 10-point variants.
  - Illegal placement and illegal exchange challenges have **no** penalty if unsuccessful (3.13.1(c), 3.13.2(f)).
- Clock: a timer is mandatory (1.4.4). Standard time is 25 minutes (5.3.5). Overtime is 10 points per minute or part minute (5.3.2). Ten minutes over is a forfeit, with the score adjustment in 5.3.3.
- Resignation is only for an emergency (5.7). The margin is the greater of 50, or the opponent's lead plus 50.

## Inference (not in the PDF)

- Engine-vs-engine play can stay adjudicated: illegal words never land. That is D-005. It is not a WESPA human challenge.
- A human challenge mode needs a pending-play state. Tiles are on the board, the score is not committed, and replacement tiles are not drawn until accept. A successful challenge returns those tiles to the same rack and records a zero-score turn. An unsuccessful challenge commits the score and then applies whichever penalty the event selected.
- Doing that inside `Game.apply` as an instant accept would skip hold, draw timing, and penalty choice.

## Decision required before code

Pick one 3.10.13(b) penalty for the first human mode: (i) +5 per word, (ii) +5 per turn, (iii) double challenge, (iv) free, or (v) 10-point. The engine should not invent a default and call it WESPA.

Word list is a separate choice. V5.1 Appendix 2 names CSW 2019. This repository still uses ENABLE and must not be labeled CSW.
