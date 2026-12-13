# Human gates (people, printers, phones; Claude can't pass these)

`scripts/final_check.py` reads the table below. A gate passes only when its **Status** starts with `PASSED`, followed by
the date and who checked it, **by role only** (e.g. `PASSED 2027-01-09, native speaker 1`), and **Evidence** names
a file in the repo or a photo or recording kept by the team. Never mark a gate passed ahead of the evidence.

Gates the code can check itself (Bangla review status, U1b, F1, F5, sessions, Round P, addresses, contacts) aren't
listed here: `final_check.py` reads them from the data.

**Cut from scope on 13 Dec 2026:** the Bangla voice clip (old H13) and U11, the audio link. The notice's QR opens `/today`;
families get the notice through the union parishad phone. No voice call is made.

| ID | Module | Gate | Status | Evidence | If it fails, disclose as |
|---|---|---|---|---|---|
| H1 | 3 | The brief, `/today` and the notice render correctly in Chrome on a Samsung Galaxy A phone and a Redmi phone, and in Safari on an iPhone (Bangla conjuncts, no tofu, nothing cut off) | NOT DONE | | "Tested in desktop Chromium only." |
| H2 | 3 | The brief printed on **2 different printers**, A4, **90 gsm or heavier**; nothing cut off; lines and the QR code sharp | NOT DONE | | "Print tested as PDF only; not on paper." |
| H3 | 3 | A native speaker reads the brief for 30 s and says "এই তালিকায় প্রথমে এই জায়গাগুলো পরিদর্শন করতে হবে" unprompted | NOT DONE | | "The brief hasn't been read by a native speaker yet." |
| H4 | 4 | The community notice printed on 2 printers; nothing cut off | NOT DONE | | "Print tested as PDF only; not on paper." |
| H5 | 4 | A native speaker names the village and at least one action within 30 s of seeing the notice | NOT DONE | | "The notice hasn't been tested with a reader." |
| H6 | 4 | The notice's QR code scans on a cheap Android phone and opens `/today` for the union | NOT DONE | | "The notice's QR was checked on screen only." |
| H7 | 6 | `/today` on the booth's Android phone: place 1 shows on mobile data, and the page reloads in airplane mode | NOT DONE | | "Tested in emulation (3G and offline), not on the booth phone." |
| H8 | 8 | `/discover`: all three key presses rehearsed with the real clicker on the booth laptop (DESIGN_SPEC QA I6) | NOT DONE | | — (must pass; otherwise use the poster script) |
| H9 | 10 | The 45-second script (FINAL_PLAN 6.2) and the paper-only script rehearsed 20 times or more by every presenter | NOT DONE | | — (must pass) |
| H10 | 12 | Deployed at the public address; `NADINET_BASE_URL` set and the briefs regenerated; every QR code opens its page | NOT DONE | | "Runs offline from the laptop; no public address yet." |
| H11 | 12 | The video made, matching the 45-second script | NOT DONE | | "No video." |
| H12 | 12 | The English voiceover recorded | NOT DONE | | "No voiceover." |
| H14 | 12 | Twilio test: one SMS reaches the team's test phone after a named approval (no voice call: the clip is cut) | NOT DONE | | "The SMS gateway was tested in console mode only." |
