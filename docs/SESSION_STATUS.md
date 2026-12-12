# Usability session status

**Deadline for this file:** 20 Dec 2026. **Owner:** the team (Claude can't recruit or run sessions).

## Status (fill in; never leave a guess)

| Date | Requests sent | Replies | Sessions confirmed | Sessions done | Notes |
|---|---|---|---|---|---|
| 12 Dec 2026 | unknown — not recorded in the repo | — | **0 known** | 0 | File created; the team fills in the real numbers |

Rules:
- **A "confirmed" session** has a named role, a date, and consent to take part. A maybe doesn't count.
- **Record every participant by role only**, never by name, unless they consented in writing (FINAL_PLAN 7.3).
- **Round P** (3-user prototype test, 19–20 Dec) is separate from rounds 1–2. Record it under "Round P" below.

## Requests (Module 11): all 12 sent on day 1

One row per request, by role only (FINAL_PLAN 7.2). Fill in "Sent" the day it goes out; Claude can't send them.
The message is FINAL_PLAN 7.3's consent text plus the date options; the expert email is FINAL_PLAN 7.5.

| # | Role (FINAL_PLAN 7.2) | Office / area | Channel | Sent (date) | Reply | Session date | Consent |
|---|---|---|---|---|---|---|---|
| 1 | PIO or UNO's office | Kazipur | | | | | |
| 2 | PIO or UNO's office | Chauhali | | | | | |
| 3 | PIO or UNO's office | Bhuapur | | | | | |
| 4 | PIO or UNO's office | Nagarpur | | | | | |
| 5 | Union parishad member | a union on this reach | | | | | |
| 6 | BWDB SDE or XEN | Sirajganj O&M | | | | | |
| 7 | BWDB SDE or XEN | Tangail O&M | | | | | |
| 8 | NGO programme officer | chars of this reach | | | | | |
| 9 | NGO programme officer | chars of this reach (a second NGO) | | | | | |
| 10 | Char resident or elder (notice task T6 only) | through a personal contact | | | | | |
| 11 | Native speaker 1: labels village ranges (U1b) | from the reach | | | | | |
| 12 | Native speaker 2: checks 40 stretches, proofreads all Bangla | from the reach | | | | | |

`scripts/final_check.py` reads these two lines. Update them with the table, never ahead of it.

```
REQUESTS_SENT: 0
SESSIONS_CONFIRMED: 0
```

## Round P (prototype, 19–20 Dec)

| # | Role | Device | T1 time (s) | Found place 1 < 60 s? | Hesitated at | Misread | Gave up at |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

**Gate (Module 9):** if 2 of 3 can't find place 1 in under 60 s, the design is wrong. Redesign before U4 code is frozen.

## Session fallback (Module 0): activate if **0 sessions are confirmed on 20 Dec**

`scripts/final_check.py` reads the line below. Set it to `ACTIVE` on 20 Dec if no session is confirmed.

```
FALLBACK: INACTIVE
```

When it's ACTIVE, all of these change before the deck is final:
1. **Demo, 6–16 s:** drop "in [X] seconds". Say: "They open it and see where to send the team first."
2. **Claims:** "Officials found it useful" and "an officer finds where to go first in under a minute" are **not** used
   (FINAL_PLAN 5.8 rows 1 and 6 become "not earned").
3. **Slide 4:** "The tool is designed for upazila officers; it has not yet been tested with real users."
4. **FINAL_PLAN Part 10 answers that cite session data** are rewritten to say "not yet tested with officials", including
   "Did real officers use it?". The recovery answer in 6.3 becomes: "Not yet. We tested the prototype with [n] people
   who aren't officials; a pilot with an upazila office is the next step."
5. **Round P results may still be quoted**, labelled as non-officials.

The demo stays honest either way: only the session numbers disappear.
