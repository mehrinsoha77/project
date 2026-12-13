# NadiNet design spec v1.0 (12 Dec 2026)

**DESIGN SYSTEM: NADINET — SPECIFIED-OR-NOTHING, TESTED-OR-NOTHING, USABLE-ON-A-CHEAP-PHONE-OR-NOTHING**

| Status | |
|---|---|
| Specified | Yes. Every screen, state, paper output and token below has an exact value. |
| Tested with users | **No.** The 3-user prototype test is scheduled for 19–20 Dec (Part 6). Until it runs, this spec is a hypothesis. |
| Bangla text | **A draft written by Claude.** Every Bangla string must be proofread by a native speaker from the reach before it ships (FINAL_PLAN rule 3). |
| Source of truth | This file covers design. `FINAL_PLAN.md` covers scope, dates and claims. If they disagree, FINAL_PLAN wins on scope and this file wins on pixels. |

Every number marked **measured** was measured in this repository on 12 Dec 2026, with the command or file given. Every other
number is a design decision. Where the brief asked for something that is wrong or impossible, Part 0 says so and gives the replacement.

---

## Part 0 — Where the brief was wrong, and what this spec does instead

| # | The brief said | What's true (measured unless marked) | What this spec does |
|---|---|---|---|
| 0.1 | "< 100 KB first load on mobile" | `next build` (Next 14.2.33): **87.6 KB of JS is shared by every route**. `/dashboard` is 227 KB and `/demo` 263 KB (First Load JS, compressed). The Bangla webfont is **44,352 B (400) + 47,788 B (700)**. Subsetting brings these to 39,136 and 42,576 B (measured with pyftsubset). | The three field screens (`/today`, `/who`, `/field-check`) become **static HTML pages with no framework**, rendered from the data by a script. They use the **phone's own Bangla font**: every Android ≥ 7 and iOS ≥ 12 ships one. Budget: **≤ 36 KB, or ≤ 75 KB if the fallback font is needed** (1.12). `/discover` and `/evidence` stay in Next.js and are laptop-only. |
| 0.2 | "Stale = 24–48 hours, very stale = 48+" | Track 150 revisits every **12 days** (225 of 270 gaps). Gaps of 24, 36, 48, 60 and 72 days occur: **2023 has a 72-day gap**. A list can't be stale after 2 days, because no newer list exists. | Fresh ≤ 14 days after the pass; stale 15–24; very stale 25–28; **expired > 28**, when the 4-week forecast window has passed (1.8). |
| 0.3 | "12 pt Bangla on paper is too small" | Agreed. At 12 pt, the below-line vowel sign ু reaches 0.97 mm below the baseline (measured from the Noto Sans Bengali outlines). Cheap toner fills that in. | Bangla minimum on paper is **13 pt**, body is **14 pt**, and nothing Bangla is smaller (3.1). |
| 0.4 | "The prototype has been tested with 3 users" | It hasn't. No prototype exists yet. | Part 6 is the test plan. The closing line at the end is qualified. |
| 0.5 | "Figma prototype" | The Figma connector failed to connect in this session (proxy refused). | The prototype is a **static HTML prototype on a real phone plus printed paper** (Part 6). It is built from the same code the field screens will use, so it isn't throwaway work. |
| 0.6 | "Sound cues for the demo" | The booth hall is noisy, and the judge is holding the phone. | **No sound.** Every transition has a spoken presenter cue instead (4.4). |
| 0.7 | "Long-press and swipe behaviour" | On Android, long-press and edge swipes belong to the system (text selection, the back gesture). Hidden gestures can't be found by first-time users. | **No long-press or swipe actions anywhere.** The spec lists what each does: nothing, or the browser default (2.0.4). |
| 0.8 | FINAL_PLAN 5.5: "community notice, A4 or A5" | Scaling A4 to A5 (71%) turns 14 pt into 9.9 pt, which breaks 0.3. | **A4 only in v1.** An A5 notice would be its own layout, built only if the sessions ask for it. |
| 0.9 | (not in the brief) | The existing Bangla SMS (`src/alerts/send_alert.py:45`) is **174 characters = 3 SMS parts**. Bangla SMS use UCS-2: 70 characters in one part, 67 per part when split. A typical village name adds about 10. | Screen B shows a **live part counter**. The native speaker writes a shorter text: target **≤ 134 characters including the place name (2 parts)**. |
| 0.10 | (not in the brief) | The model's reasons are **English sentences** built in `src/explain/shap_reasons.py:48–87`: 19 templates. | Handoff requirement H1: reasons are emitted as `(template_key, values)` so the page can render Bangla. The Bangla templates are in 7.6. |
| 0.11 | "Map interactions" | Two listed places can be 200 m apart, which is about 3 px at union scale. Two tap targets of 44 px would overlap. | **Map pins aren't tappable.** The list is the control and the map is a picture of it. Selecting a row highlights its pin (1.9). |
| 0.12 | (not in the brief) | In luminance, `risk-high` and `river-deep` are almost the same (**contrast 1.14**), as are `ink` and `river-deep` (1.85). | Red pins on blue bank lines get a 2 px white halo. Tiers are told apart by **shape and fill**, never by colour alone (1.3, 1.9). |

---

## Part 1 — Design system

### 1.1 Five principles (every decision below traces to one)
1. **The answer above the fold.** On a 360×560 viewport (a 360×640 phone minus Chrome's bars), place 1 is visible without scrolling.
2. **Bangla is designed, not translated.** Its own line heights, its own minimum sizes, no letter-spacing, Bengali digits.
3. **Black-and-white safe.** Every meaning survives a monochrome laser print and colour-blind viewing: shape and words first, colour second.
4. **Cheap phone first.** Built for a 2019-era Android phone (2 GB RAM, Chrome, 360 px wide, a 3G-class network). The laptop is the enlargement.
5. **Nothing hidden.** No gestures, no hover-only content, no icon-only buttons except Close (which has a Bangla label).

### 1.2 Typography

#### 1.2.1 The seven sizes (screen)
Sizes are written in `rem` (1 rem = 16 px) so they follow the phone's font-size setting. The px values are at 100%.

| Token | px | rem | Bangla line height | Latin line height | Weight | Used for | Bangla allowed? |
|---|---|---|---|---|---|---|---|
| `fs-micro` | 13 | 0.8125 | — | 18 px | 400 | Stretch IDs (`W-12300`), coordinates, URLs, source lines | **No, never.** Latin only |
| `fs-small` | 16 | 1 | 26 px | 22 px | 400 | Pass date, tier label, reasons in rows, footers, captions | Yes (Bangla minimum on screen) |
| `fs-body` | 18 | 1.125 | 30 px | 26 px | 400 / 700 | Body text, sheet reasons, form text, buttons | Yes |
| `fs-h2` | 20 | 1.25 | 32 px | 28 px | 700 | Place names in rows, sheet titles, app name | Yes |
| `fs-h1` | 24 | 1.5 | 36 px | 30 px | 700 | Screen headline; `/discover` captions | Yes |
| `fs-display` | 40 | 2.5 | 56 px | 48 px | 700 | `/discover` and `/evidence` headlines (laptop only) | Yes |
| `fs-hero` | 120 | 7.5 | 132 px | 120 px | 700 | `/discover` big numbers: "56%", "9/20" (laptop only) | Digits only |

**Why Bangla line heights are taller (measured).** Noto Sans Bengali's line box is 995 + 408 = **1.403 em** (OS/2 winAscent and winDescent).
The vowel sign ি reaches 896/1000 above the baseline, and ৃ reaches 271/1000 below it. A line height under 1.4 clips stacked marks
or makes them collide between lines. These specs use about **1.6 for Bangla** (exact px above) and about 1.35 for Latin.

#### 1.2.2 Bangla typography (separate spec)

| Property | Value | Why |
|---|---|---|
| Font, field screens | `font-family: "Noto Sans Bengali", "Noto Sans Bengali UI", "Kohinoor Bangla", "Bangla Sangam MN", "Nirmala UI", "Vrinda", sans-serif;` and **no @font-face download** | Android's Bangla fallback is Noto Sans Bengali; iOS has Kohinoor Bangla; Windows has Nirmala UI. That's 0 bytes downloaded. |
| Fallback font, field screens | Only if the shaping test (below) fails on a test phone: self-hosted subset `bn-400.woff2`, **39,136 B, weight 400 only**, `font-display: swap`, `unicode-range: U+0980-09FF, U+200C-200D, U+25CC` | Keeps the page under 100 KB. Bold then comes from the system font, or from synthetic bold on 2 strings only (the headline and place names); the test phones decide. |
| Font, `/discover`, `/evidence` and print | Noto Sans Bengali 400 and 700, self-hosted (`@fontsource/noto-sans-bengali` 5.3.1), embedded in the PDFs | The laptop is offline at the booth, so no Google Fonts call. Print needs identical metrics on every printer. |
| Weights | **400 and 700 only** | 300 thins the strokes until the conjuncts break on cheap screens. |
| Italic | **Never.** Emphasis = weight 700 or colour | Bangla has no italic tradition, and synthetic oblique breaks the headstroke (মাত্রা). |
| Underline | Links only: 1 px, offset 4 px | Keeps the underline clear of the below-line marks ু ূ ৃ. |
| Letter-spacing | **0, always** | Any tracking breaks the joined headstroke into pieces. |
| Word breaking | `word-break: normal; overflow-wrap: break-word; hyphens: manual;` | Never `break-all`, which splits conjuncts. A word breaks only if it's longer than the whole line. |
| Alignment | `text-align: start`. **Never justify** | Justified Bangla stretches spaces unevenly, and narrow columns get rivers of white. |
| Line length | 328 px on phone; 560 px max on laptop | About 35 Bangla characters per line at 18 px on a phone. |
| Digits | **Bengali digits ০–৯** for all numbers in Bangla mode, from a fixed table, not `Intl` (whose output differs between browsers) | IDs, URLs and coordinates stay in Latin digits, set in `fs-micro`. |
| Dates | `{d} {month} {yyyy}` with Bengali digits and the month table in 7.6, e.g. **১২ জুলাই ২০২৩**. No weekday, no comma | One format everywhere, screen and paper. |
| Distances | `{n} মিটার`, `কিমি {n.n}`. Always words, never "m" | Low-literacy readers don't know "m". |
| Mixed text | Each Latin run is wrapped in `<span lang="en">` | So TalkBack switches to the English voice. |

**Shaping test string** (a QA gate on every test phone and every printer):
`ক্ষ জ্ঞ ত্র শ্র ন্ত্র স্প্র র্ক ক্র ঙ্ক হ্ম দ্ধ ন্দ্ব ৎ ড় ঢ় য় কু রু রূ হৃ শু গু ক্ষু ত্তি`, plus every union and village name in the gazetteer.
It passes if a native speaker reads every cluster correctly: no dotted circles (◌), no split conjuncts, and no overlapping marks.

#### 1.2.3 Latin typography (separate spec)

| Property | Value |
|---|---|
| Font, field screens | `system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif`; 0 bytes |
| Font, `/discover`, `/evidence` and print | Noto Sans 400 and 700, self-hosted (Latin subset 10,352 B and 10,408 B, measured) |
| Numbers in data | `font-variant-numeric: tabular-nums` in tables and counters, so columns don't jitter |
| Letter-spacing | 0. No all-caps runs longer than 3 letters ("EN", "PDF", "CSV" only) |
| Line heights | As in 1.2.1 |
| English mode | The same tokens. English runs about 20% shorter than Bangla, so the layouts are sized for Bangla and English never overflows |

### 1.3 Colour: exactly seven

| Token | Hex | Role | Never use for |
|---|---|---|---|
| `ink` | `#1B1F23` | All primary text, the Watch-tier outline, icons | — |
| `slate` | `#56606B` | Secondary text (dates, IDs, captions), borders of inputs | Text on `caution` (3.94, fails) |
| `paper` | `#FFFFFF` | Background, text on dark fills | — |
| `river-shallow` | `#DDEBF3` | Water fill on maps, the selected row and the selected option, the offline banner, skeleton blocks | Text, or any line carrying meaning (1.22 against paper) |
| `river-deep` | `#0B4F6C` | Primary buttons, links, bank lines, focus ring, the "came back" squares, success text | Next to `risk-high` with no white separation (1.14) |
| `risk-high` | `#A3161A` | The Highest tier only (badge, pin, label), plus the 4 px rule on the very-stale and error banners | Anything decorative. Red means one thing |
| `caution` | `#F4C542` | Banner background for stale, very stale and demo | Text, lines, or anything on white that must be seen (1.63) |

There's no dark mode: `color-scheme: light` is forced, for sunlight on a riverbank.
The banner and backdrop shadows use `ink` with alpha (`rgba(27,31,35,0.40)` for the backdrop and `0.16` for the sheet shadow).

#### 1.3.1 Contrast (measured, WCAG 2.x formula; every pair the spec uses)

| Foreground | Background | Ratio | Needed | Result | Where it's used |
|---|---|---|---|---|---|
| ink | paper | **16.58** | 4.5 | Pass | All body text |
| ink | river-shallow | **13.62** | 4.5 | Pass | Selected row, offline banner |
| ink | caution | **10.19** | 4.5 | Pass | Stale, very-stale and demo banners |
| paper | river-deep | **8.94** | 4.5 | Pass | Primary button text |
| river-deep | paper | **8.94** | 4.5 | Pass | Links, secondary button text, success text |
| paper | risk-high | **7.82** | 4.5 | Pass | Digits in the Highest badge |
| risk-high | paper | **7.82** | 4.5 | Pass | "সবচেয়ে বেশি ঝুঁকি" label |
| river-deep | river-shallow | **7.34** | 3 (non-text) | Pass | Bank lines over water; selected-option border |
| slate | paper | **6.40** | 4.5 | Pass | Dates, captions, IDs |
| risk-high | river-shallow | **6.42** | 3 (non-text) | Pass | Highest pin on water |
| river-deep | caution | **5.50** | 3 (non-text) | Pass | Icons on banners (we use ink, so this is spare) |
| slate | river-shallow | **5.26** | 4.5 | Pass | Captions on the selected row |
| risk-high | caution | **4.81** | 3 (non-text) | Pass | The 4 px rule on the very-stale banner |
| slate | caution | **3.94** | 4.5 | **Fail** | **Forbidden.** Banners use `ink` text only |
| ink | risk-high | 2.12 | — | Not used | — |
| ink | river-deep | 1.85 | — | Not used for meaning | Watch pins sit on lines, so the white fill separates them |
| risk-high | river-deep | 1.14 | — | **Separated by a 2 px paper halo** | Highest pins over bank lines |
| caution | paper | 1.63 | — | Banner edge only; the text and icon carry the meaning | Banners |
| river-shallow | paper | 1.22 | — | Decorative only | Water, dividers |

Focus ring: `river-deep`, 3 px, offset 2 px. Against paper that's 8.94, which passes WCAG 2.2 focus appearance.
On a `river-deep` button, the 2 px paper gap shows the ring outside the button.

### 1.4 Spacing: exactly six values

| Token | px | Used for |
|---|---|---|
| `s-1` | 4 | Icon-to-text inside chips; underline offset |
| `s-2` | 8 | Icon-to-label in buttons; between lines of a stacked group |
| `s-3` | 12 | Row padding (top and bottom); gap between stacked buttons; between label and input |
| `s-4` | 16 | **Phone side margin**; banner padding (sides); between a heading and its content |
| `s-5` | 24 | Between sections on phone; before the footer |
| `s-6` | 32 | **Laptop side margin**; gap between laptop columns; bottom padding of every page |

No other spacing value is allowed. Layout sizes (48, 56, 72, 328…) are **component sizes**, not spacing (1.5).

**Grids.**
- **Phone (320–599 px, baseline 360):** one column, `16 | 328 | 16` at 360. At 320 the column is 288.
- **Tablet (600–1023 px):** the phone layout, centred, max-width 560.
- **Laptop (≥ 1024 px, baseline 1280):** `32 | 560 | 32 | 624 | 32` (list | gap | map), max content width 1216, centred above 1280.
- **`/discover`:** a fixed **1280 × 720 stage**, scaled uniformly by `min(vw/1280, vh/720)` and letterboxed on paper, so it looks identical on any booth screen.

### 1.5 Fixed component sizes

| Token | Value | Rule |
|---|---|---|
| `tap-min` | **48 × 48 px** | Every interactive element. This exceeds the brief's 44 × 44 on purpose: 48 dp is Android's own minimum. Inline links get vertical padding to reach 48. |
| `bar-h` | 56 px phone / 64 px laptop | Top bar |
| `btn-h` | 48 px | All buttons; field-check options are 56 |
| `row-min` | 72 px | Place row minimum; the typical row is 108 (2.1.3) |
| `icon` | 24 px in buttons and rows; 20 px in banners | Square, `currentColor` |
| `radius` | 4 px (buttons, inputs, banners) and 12 px (sheet top corners) | Only these two |
| `border` | 1 px (inputs, dividers) and 2 px (secondary buttons, Watch outline, selected option) | Only these two |
| `focus` | 3 px ring, 2 px offset | 1.3.1 |
| `halo` | 2 px `paper` stroke around map pins | 0.12 |

### 1.6 Components

Every component has the states default, focus-visible, active (pressed) and disabled where it applies. **Pressed** = `filter: brightness(0.9)` for 100 ms. Disabled controls aren't used (see C10).

| ID | Component | Exact spec |
|---|---|---|
| **C1** | TopBar | Height 56 (laptop 64), `paper`, 1 px `river-shallow` bottom border. Left: on home screens the app name "নদীনেট" (`fs-h2` 700 `ink`, x = 16); on sub-screens a Back button (48 × 48, left arrow icon 24, label "পেছনে" for screen readers) and then the screen name. Right: language toggle C2. |
| **C2** | LanguageToggle | Two segments, "বাংলা" and "EN", each **56 × 48**, joined, 1 px `slate` border, radius 4. Selected: `river-deep` fill and `paper` text. Unselected: `paper` fill and `ink` text, `fs-small` 700. `role="radiogroup"` with the label "ভাষা". The choice is stored in `localStorage.lang` and sets `<html lang>`. |
| **C3** | Banner | Full width, padding 12 / 16, min-height 48, radius 0 on phone and 4 on laptop. Icon 20 at the start, gap 8, text `fs-small` (26 lh) in `ink`. Variants: **offline** (`river-shallow`, cloud-off icon); **stale** (`caution`, clock icon); **very stale and expired** (`caution`, 4 px `risk-high` left rule, alert icon, first sentence 700); **demo** (`caution`, info icon, `position: sticky; top: 0`); **error** (`paper`, 4 px `risk-high` left rule, 1 px `slate` border, alert icon). `role="status"` (error: `role="alert"`). Never dismissible: it goes away when the condition does. |
| **C4** | UnionSelect | Phone: a **native `<select>`** (the system picker is the most accessible on Android), 328 × 48, 1 px `slate` border, radius 4, padding 0 44 0 12, `fs-body` 700 `ink`, chevron-down 24 at right 12. Each option reads "{ইউনিয়ন} ইউনিয়ন, {উপজেলা}". The label "ইউনিয়ন বেছে নিন" is visually hidden. Laptop: a disclosure button 280 × 48 "ইউনিয়ন: কাজিপুর +২ ▾" that opens a checkbox list. Each item is 48 tall with a 24 px checkbox; the list is max 400 tall and scrolls. |
| **C5** | LineMap | Inline SVG, see 1.9. Phone 328 × 240; laptop 624 × (viewport − 192, min 560); print as in 3.2. `role="img"` with an `aria-label` (7.5). |
| **C6** | PlaceRow | A full-width `<button>`, min-height 72, padding 12 / 0, 1 px `river-shallow` divider below. Columns: the **rank badge C7** at x 0–32; text block x 44–296; chevron-right 24 `slate` at x 304, vertically centred. Text block: line 1 place name `fs-h2` 700 `ink` (wraps, max 2 lines); line 2 the tier (C7 marker 12 + gap 8 + label `fs-small`: `risk-high` for Highest, `slate` for Watch); line 3 the top reason, `fs-small` `ink`, clamped to 2 lines (all reasons are in the sheet). Selected (its sheet is open, or chosen on laptop): `river-shallow` background. |
| **C7** | RankBadge and TierMarker | Badge 32 × 32 circle, digits `fs-small` 700. **Highest:** `risk-high` fill, `paper` digits. **Watch:** `paper` fill, 2 px `ink` outline, `ink` digits. Marker (next to the tier label) is 12 × 12 with the same filled or outlined rule. Filled vs outlined is the meaning; colour is the reinforcement. In print, black fill vs black outline (3.1). |
| **C8** | Sheet | Below 1024 px a **bottom sheet**: top corners radius 12, max-height 90% of the viewport, content scrolls, `ink` backdrop at 40% alpha. At 1024 px and above a **right drawer**, 420 wide, full height, over the map, no backdrop. Header 56: title `fs-h2` 700 at x 16; Close button 48 × 48 at the right (x icon 24, label "বন্ধ করুন"). Opens with `translateY(100%) → 0` (drawer: `translateX`), **200 ms**, `cubic-bezier(0.2, 0, 0, 1)`; closes in 160 ms. Focus moves to the title on open and returns to the row on close. `role="dialog"`, `aria-modal="true"` on phone. |
| **C9** | Sparkline | 328 × 120 phone and 388 × 120 drawer. The bank position over the last 12 months relative to 12 months ago; positive is toward the river. Line 2 px `river-deep`; a zero line 1 px `slate` dashed 4 4; the last point is a 6 px dot. Two axis labels only, `fs-small` `slate`: start month and end month (e.g. "জুলাই ২০২২" / "জুলাই ২০২৩"). The text summary under it carries the meaning (`fs-small` `ink`): "১২ মাসে তীর {n} মিটার সরেছে". The SVG is `aria-hidden`. |
| **C10** | Button | **Primary:** `river-deep` fill, `paper` text, `fs-body` 700, height 48, padding 0 16, radius 4, optional icon 24 + gap 8. **Secondary:** `paper` fill, 2 px `river-deep` border, `river-deep` text. **Text link:** `river-deep`, `fs-body`, 1 px underline at offset 4, padded to 48 tall. Phone buttons are **full width (328) and stacked** with gap 12, never side by side: "পরিদর্শনের ফল জানান" with its icon is 194 px and doesn't fit half of 328. **No disabled buttons:** a button that can't act yet stays enabled and shows an inline message explaining why. |
| **C11** | StatusStepper | Vertical, 4 steps, each 40 tall, a 2 px `slate` connector line. Done: a 16 px `river-deep` filled circle with a check, text `fs-small` `ink`. Current: a 16 px circle with a 2 px `river-deep` outline, text `fs-small` 700. To do: a 16 px circle with a 1 px `slate` outline, text `fs-small` `slate`. `aria-current="step"` on the current step. |
| **C12** | TextArea | Width 328, min-height 176 (5 lines of 30 + padding 12 / 12 + borders), `fs-body` Bangla, 1 px `slate` border, radius 4; focus is a 2 px `river-deep` border plus the ring. The label sits above (`fs-small` 700). **No placeholder text.** A counter underneath is `fs-small` `slate`, `aria-live="polite"`. |
| **C13** | OptionGroup (field check) | 3 options stacked, each 328 × 56, gap 12, 1 px `slate` border, radius 4, icon 24 + gap 12 + label `fs-h2` 700. Selected: `river-shallow` fill, 2 px `river-deep` border, and a check icon 24 at the right. `role="radiogroup"`; each option is `role="radio"` with `aria-checked`. Arrow keys move between options. |
| **C14** | Footer | Padding top 24, bottom 32. Line 1 "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।" (`fs-small` 700 `ink`). Line 2, the skill line (`fs-small` `slate`). Line 3 the text link "প্রমাণ দেখুন →" to `/evidence`. |
| **C15** | InlineStatus | Replaces toasts, which vanish and are missed by screen readers. A line of `fs-small` text under the control that caused it, with an icon 20: success in `river-deep` with a check; error in `ink` with an alert icon and the 4 px `risk-high` rule. `role="status"`. It stays until the next action. |
| **C16** | Skeleton | Grey blocks in `river-shallow`, **no shimmer animation**. Row skeleton: badge circle 32, text bars 200 × 16 and 140 × 16. Shown while loading, with the text "তালিকা আনা হচ্ছে…" (`role="status"`). |

### 1.7 Icons
- **Source:** Lucide (ISC licence), copied as inline SVG paths: no icon font, no request.
- **Shape:** 24 × 24 viewBox, 2 px stroke, round caps and joins, `fill: none`, `stroke: currentColor`.
- **The set (15):**
  - chevron-down, chevron-right, arrow-left (back), x (close)
  - printer, share-2, file-down (PDF/CSV), link (copy link)
  - phone, play, check, triangle-alert, cloud-off, clock, info
- **Three custom field-check glyphs**, drawn to the same grid (24 × 24, 2 px):
  - **eroding:** a bank profile with a broken edge and falling blocks
  - **stable:** a bank profile with an intact edge
  - **not-reached:** a path with a barrier
  - They're **tested for comprehension in Part 6**; if fewer than 2 of 3 users name them right, they're replaced by text only.
- **Rule:** an icon always has a visible text label, except Close (which has a Bangla `aria-label`). Icons are `aria-hidden="true"`.

### 1.8 Freshness rules (one definition for screens, paper and SMS)

"Age" = today's date (Asia/Dhaka) − the pass date. "Next update" = pass date + 12 days, shown as "আনুমানিক" (approximately).

| State | Age | Screen | Paper brief | Drafting a warning |
|---|---|---|---|---|
| **Fresh** | 0–14 days | Freshness line only | Normal | Allowed |
| **Stale** | 15–24 days (one pass missed) | **Stale banner** (C3): "এই তালিকা {n} দিন পুরনো। নতুন স্যাটেলাইট ছবি এখনো আসেনি; পরের ছবি আনুমানিক {date}।" | Adds "এই তালিকা {n} দিন পুরনো" under the header, 14 pt 700 | Allowed |
| **Very stale** | 25–28 days | **Very-stale banner** (C3), sticky: "সতর্কতা: এই তালিকা {n} দিন পুরনো। নদী এর মধ্যে বদলে থাকতে পারে — শুধু এর ওপর ভরসা করবেন না।" | A boxed warning 18 pt 700 at the top, 2 pt black border | Allowed; Screen B shows the age to the approver |
| **Expired** | > 28 days (the 4-week forecast window is over) | **Expired banner** (very-stale style): "এই তালিকার মেয়াদ শেষ ({date} পর্যন্ত ছিল)।" Rows render in `slate`, and the tier labels are replaced by "মেয়াদ শেষ" | The brief **won't generate**. It shows a message instead | **Blocked**, with an inline message (C15) explaining why |

The 12-day expectation comes from the measured revisit (225 of 270 gaps are 12 days). Longer gaps happen (up to 72 days in 2023), and the banners say why: the satellite didn't pass, not that the app broke.

### 1.9 Map style
- **Engine:** inline SVG drawn from the data. **No tiles, no Leaflet, no network.** The whole reach as one bank-line path is 3,924 B gzipped (measured); a union window is smaller.
- **Projection:** equirectangular centred on the union, x scaled by cos(latitude). **North is up, always**, because locals know the river runs north–south.
- **Extent:** the union's listed places plus 1 km padding, fitted into the frame. If fewer than 2 places are listed, the extent is the union's whole bank length.
- **Layers, bottom to top:**
  - **water** (between the two latest bank lines): `river-shallow` fill.
  - **bank lines** (latest pass): `river-deep`, 2 px.
  - **pins:** 28 px circles with the rank digit in `fs-small` 700. Highest: `risk-high` fill, `paper` digit. Watch: `paper` fill, 2 px `ink` outline. Every pin has a **2 px `paper` halo**.
  - **selected pin:** an extra 4 px `river-deep` ring outside the halo.
  - **labels** (`fs-small` `ink`, on a `paper` rectangle at 85% alpha): "পশ্চিম তীর" and "পূর্ব তীর" once each; the north mark "উ" with an arrow; a 1 km scale bar (2 px `ink`) labelled "১ কিমি".
  - Landmarks only if inside the extent: Bangabandhu Bridge (from `reach.json bridge`), the Sirajganj town marker.
- **Overlap:** if two pins are closer than 30 px, the later one is offset 30 px perpendicular to the bank with a 1 px `ink` leader line. Ranks stay legible; geometry is approximate, which the caption says: "আনুমানিক অবস্থান".
- **Interaction:** none (0.11). Selecting a row highlights its pin. Pins aren't focusable.
- **Print:**
  - water: no fill (toner dithering makes Bangla labels on grey unreadable)
  - bank lines: 2 pt black
  - Highest: a black disc with white digits; Watch: a white disc with a 1 pt black ring
  - labels: 13 pt minimum (3.1)

### 1.10 Motion
| What | Duration | Easing |
|---|---|---|
| Sheet open / close | 200 / 160 ms | `cubic-bezier(0.2, 0, 0, 1)` |
| Pressed state | 100 ms | linear |
| Banner appear | none (instant) | — |
| Page navigation | none (instant; cached static pages) | — |
| `/discover` sequences | see 4.2 and 4.3 | — |

- **`prefers-reduced-motion: reduce`:** every duration becomes 0 ms and each `/discover` sequence jumps to its final frame.
- **Not used:** no spinners on the field screens (C16 instead), no parallax, no count-up numbers, no haptics.

### 1.11 Language and numbers
- **Default language:** Bangla on the field screens and paper; English on `/discover` and `/evidence`. The jury is international, so those two pages are written for it.
- **Switching language:** the toggle (C2) swaps every string, digit and date, and keeps the scroll position.
- **IDs stay Latin:** stretch IDs, coordinates and URLs are always Latin in `fs-micro` `slate` with `lang="en"`.
- **Rule 7 from the plan:** no model numbers (%, probabilities, scores) on the field screens or paper. The only number about the model is the skill line.

### 1.12 Technical constraints the design depends on

| Asset (gzipped, first visit) | Budget | Basis |
|---|---|---|
| HTML: inline CSS, inline icons, the union's rows pre-rendered | ≤ 16 KB | Not built yet; checked by QA P3 |
| JS: sheet, language toggle, SW registration | ≤ 12 KB | Not built yet |
| Data: the union's list JSON (for the sheet and the other language) | ≤ 2 KB | **Measured:** a top-20 slim JSON is 492 B gzipped |
| Map SVG (inline) | ≤ 6 KB | **Measured:** the whole reach is 3,924 B gzipped |
| Fonts | **0 KB** (system); fallback ≤ 39 KB | **Measured:** subset 400 is 39,136 B |
| **Total** | **≤ 36 KB (≤ 75 KB with the fallback font)** | Brief: < 100 KB |
| Service worker | ≤ 4 KB, registered after first render | — |

- **The rows are in the HTML,** so place 1 shows **even if JavaScript fails.** JavaScript only adds the sheet, the toggle and offline storage.
- **Where the pages come from:** a script (`scripts/build_field_pages.py`, to be written) writes one page per union per pass into `app/public/f/`. Next.js serves them through rewrites: `/today/{union}` → `/f/today-{union}.html`.
- **Offline:** a service worker at `/sw.js` caches the field pages and the union JSON the user has opened (stale-while-revalidate).
- **Nothing calls the Render API on first load,** because the free tier's cold start (tens of seconds) would break the 3-second target.
- **Live operation** (rebuild after each pass) is post-WORTEC; at WORTEC the data is the past pass of 12 Jul 2023.

---

## Part 2 — Screens

### 2.0 Rules shared by every screen

#### 2.0.1 Routes
| Route | Built as | Device | Language default |
|---|---|---|---|
| `/today` | Static union picker; remembers the last union in `localStorage.union` and redirects to it | Phone first | Bangla |
| `/today/{union}` | Static page, one per union per pass (1.12) | Phone and laptop | Bangla (`?lang=en` → the English page) |
| `/today?u={a},{b}&d={date}` | Static shell plus JS: the multi-union view and the share link | Laptop | Bangla |
| `/who/{stretch_id}` | Static page, one per Highest place | Phone | Bangla |
| `/field-check/{union}` | Static page plus IndexedDB | Phone; laptop for CSV | Bangla |
| `/discover/1`, `/discover/2` | Next.js page, fixed 1280×720 stage | Booth laptop | English |
| `/evidence` | Next.js page; replaces `/about` | Laptop and phone | English, with a Bangla summary |

#### 2.0.2 States every screen must define
| State | Trigger |
|---|---|
| Default | Data present, online, fresh |
| Loading | Content not on screen yet |
| Offline | `navigator.onLine === false`, or a fetch failed with a network error and a cached copy is shown |
| Stale / very stale / expired | Pass age per 1.8 |
| Empty | Valid data, zero items for this view |
| Error | Data missing or corrupt, a server error, or storage failure, with no usable cached copy |
| Success | A user action finished (copied, saved, sent) |

#### 2.0.3 History
- **Opening a sheet** calls `history.pushState({sheet: rank})` and adds `?p={rank}` to the URL. **Android back and browser back close the sheet** (`popstate`).
- **Changing union or language** navigates. Language uses `location.replace`, so back doesn't flip languages.
- **There's never a "Leave this page?" dialog.** Drafts and reports are saved continuously (2.2, 2.3).
- **Every sub-screen has an in-app Back button** (C1), because an installed iOS web app has no browser back.

#### 2.0.4 Gestures
| Gesture | Behaviour everywhere |
|---|---|
| Tap | The only activation gesture |
| Long-press | No custom action. The browser default (text selection) is kept on text, and buttons use `-webkit-touch-callout: none` |
| Horizontal swipe | No custom action. The edge swipe stays Android's back gesture |
| Vertical swipe | Scrolls. **No drag-to-dismiss on the sheet in v1.** Part 6 checks whether users try it; if 2 of 3 do, it's added in v1.1 |
| Pinch | Page zoom allowed to 500%; `user-scalable=no` is forbidden |
| Haptics | None |

---

### 2.1 Screen A — `/today/{union}` ("Where first?")

**One question:** "Where do I send my team first this fortnight?" **One main action:** tap place 1.

#### 2.1.1 Phone wireframe (360 px wide; fresh, online, Bangla, 7 places, no banner)
```
x: 0   16                                                        344 360
y=0   ┌──────────────────────────────────────────────────────────────┐
      │ নদীনেট                                    [বাংলা][ EN ]  │  C1 56 high; toggle x=232–344
y=56  ├──────────────────────────────────────────────────────────────┤  (banner slot: 0 px when fresh)
y=72  │ এই দুই সপ্তাহে আগে কোথায় যাবেন                                  │  fs-h1 700, 36 (72 if it wraps)
y=116 │ ┌──────────────────────────────────────────────────────────┐ │
      │ │ কাজিপুর ইউনিয়ন, কাজিপুর                              ▾ │ │  C4 328×48
y=164 │ └──────────────────────────────────────────────────────────┘ │
y=172 │ স্যাটেলাইট ছবি: ১২ জুলাই ২০২৩                              │  fs-small slate, 2×26
      │ পরের আপডেট: আনুমানিক ২৪ জুলাই ২০২৩                          │
y=248 │ আগে যাবেন এই ৭টি জায়গায়                                     │  fs-body 700, 30
y=290 │ (১)  চর গিরিশ, পশ্চিম তীর                                 › │  C6 row 1, 108 high
      │      ● সবচেয়ে বেশি ঝুঁকি                                     │
      │      গত ৪ সপ্তাহে তীর ৩০ মিটার সরেছে                          │
y=399 │ (২)  [গ্রাম], পূর্ব তীর                                    › │  row 2: 399–507
      │      ○ নজরে রাখুন                                          │
      │      …                                                     │
y=508 │ (৩)  …                                                     │  ← the fold at 560: rows 1–2 fully visible
      ⋮      rows 4–7 (109 px each incl. divider) → last row ends at y=1052
y=1076│ মানচিত্র                                                    │  fs-body 700
y=1114│ ┌──────────────────────────── C5 328×240 ─────────────────┐ │
      │ │ উ↑     পশ্চিম তীর ~~~~ (১)  ~~~~ পূর্ব তীর       ১ কিমি ─ │ │
y=1354│ └──────────────────────────────────────────────────────────┘ │
y=1362│ আনুমানিক অবস্থান। নম্বর তালিকার সাথে মিলবে।                   │  fs-small slate
y=1412│ [   তালিকা পাঠান / প্রিন্ট করুন   ]                         │  C10 primary 328×48
y=1472│ [   পরিদর্শনের ফল জানান                  ]                         │  C10 secondary 328×48
y=1544│ তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।                              │  C14
      │ পরীক্ষায় (২০২৩–২৫) তালিকার প্রতি ২০টির মধ্যে গড়ে প্রায় ৮টিতে …   │
      │ প্রমাণ দেখুন →                                               │
y≈1676└──────────────────────────────────────────────────────────────┘  bottom padding 32
```
- **The list comes before the map on the phone.** This changes the FINAL_PLAN 5.4 mockup, for principle 1: with the map first, place 1 starts at y ≈ 540, below the fold.
- **The y values are for this default content.** The page is a vertical stack, so a banner or a 2-line headline pushes everything down by its height.
- **At 320 px:** the column is 288, the toggle segments stay 56, and the place names wrap.

#### 2.1.2 Laptop wireframe (1280 px)
```
x: 32                              592 624                                    1248
y=0    C1 TopBar 64 high (app name x=32; toggle right-aligned to x=1248)
y=88   H1 fs-h1 (x=32)                                      [ইউনিয়ন: কাজিপুর +২ ▾] 280×48 at x=968, y=84
y=132  freshness, 2 lines
y=208  [PDF ব্রিফ] [CSV] [লিংক কপি]  (C10 secondary, gap 12)    ┌──── C5 map 624 × (viewport−224, min 560) ───┐
y=280  rows, 560 wide (text block 480)                        │ sticky, top 16                              │
       grouped by union when several are chosen:               │ shows the union of the selected row,        │
       subheading "কাজিপুর ইউনিয়ন" fs-body 700; ranks restart  │ caption "মানচিত্র: কাজিপুর ইউনিয়ন"         │
       at ১ in each union (plan rule 4)                        └─────────────────────────────────────────────┘
       C14 footer after the last row
Drawer (C8): 420 wide, x=860–1280, full height, over the map.
```

#### 2.1.3 Row (C6) anatomy, phone
| Part | x | y within the row | Size | Type | Colour |
|---|---|---|---|---|---|
| Rank badge | 0–32 | 12–44 | 32×32 | `fs-small` 700 | Highest: `risk-high` fill and `paper` digit. Watch: `paper` fill, 2 px `ink` ring, `ink` digit |
| Place | 44–296 | 12–44 | 252 wide, 1–2 lines | `fs-h2` 700 (32 lh) | `ink` |
| Tier | 44–296 | 44–70 | marker 12 + gap 8 + label | `fs-small` (26 lh) | Highest label `risk-high`; Watch label `slate` |
| Top reason | 44–296 | 70–96 | 1–2 lines, clamped | `fs-small` | `ink` |
| Chevron | 304–328 | centred | 24 | — | `slate` |
| Tap area | 0–328 | whole row | 328 × ≥ 108 | — | — |

**The place name rule** (from U1b):
- A village range that has been checked: "{গ্রাম}, {পশ্চিম/পূর্ব} তীর".
- Anything unchecked: "{ইউনিয়ন}, কিমি {১২.৪}, {তীর}".
- A guessed name is never shown.
- The stretch ID appears only in the sheet, in `fs-micro`.

#### 2.1.4 Sheet (after tapping a row), phone
| Order | Content | Spec |
|---|---|---|
| 1 | Header: place name + Close | 56 high; `fs-h2` 700; Close 48×48 at x 296–344 |
| 2 | Tier line | C7 marker + label, `fs-small` |
| 3 | "কেন তালিকায়" | `fs-body` 700, 24 above |
| 4 | The reasons, all of them (up to 3) | `<ul>`; `fs-body` (30 lh); a 6 px `ink` dot at x 16, text at x 32; gap 8 |
| 5 | Actions (24 above) | Highest: primary "সতর্কবার্তার খসড়া" → `/who/{id}`; then (12 gap) secondary "পরিদর্শনের ফল জানান" → `/field-check/{union}?p={rank}`. **Watch:** no draft button; instead `fs-small` `slate`: "সতর্কবার্তা শুধু 'সবচেয়ে বেশি ঝুঁকি' জায়গার জন্য।" |
| 6 | "গত ১২ মাসে তীর" + C9 sparkline + text summary | 24 above |
| 7 | IDs line | `fs-micro` `slate` `lang="en"`: `W-12300 · 24.4412 N, 89.6721 E · pass 20230712_S1A` |

**The decision comes before the history:** the actions sit above the chart.

#### 2.1.5 "Send or print" sheet
A small C8 sheet, title "তালিকা পাঠান বা প্রিন্ট করুন", with two primary-size options stacked:
- **"PDF ব্রিফ খুলুন"** opens `/f/brief-{union}-{date}.pdf` in the phone's PDF viewer, which has share and print. The PDF must be ≤ 150 KB (QA P6).
- **"লিংক পাঠান"** calls `navigator.share({title, url})`. If share isn't supported, it copies the link and shows C15 "লিংক কপি হয়েছে".

#### 2.1.6 States
| State | What the user sees (all strings in 7.6) |
|---|---|
| **Default** | 2.1.1 |
| **Loading** | The page is static and its rows are in the HTML, so there's no loading state we draw on the phone: the browser shows the page as bytes arrive. The laptop multi-union view uses C16 skeletons (3 rows) plus "তালিকা আনা হচ্ছে…". **Slow** (more than 8 s with no data): C15 "নেটওয়ার্ক ধীর। একটু অপেক্ষা করুন, বা পরে আবার চেষ্টা করুন।" and a secondary "আবার চেষ্টা করুন" button |
| **Offline, cached** | Offline banner: "ইন্টারনেট নেই। {তারিখ}-এর জমা রাখা তালিকা দেখানো হচ্ছে।" Everything works except "লিংক পাঠান" (C15: "লিংক পাঠাতে ইন্টারনেট লাগবে") |
| **Offline, never opened** | The SW can't help on a first visit. The browser shows its own offline page; we can't draw anything. The **paper brief and the QR code** are the fallback, and the brief says so: "ইন্টারনেট না থাকলে এই কাগজই তালিকা" |
| **Stale / very stale / expired** | Banners per 1.8. When expired, rows are `slate`, the tier label is "মেয়াদ শেষ", and the sheet has no draft button |
| **Empty** (no places in this union this pass) | Instead of the list: "এবারের তালিকায় {ইউনিয়ন}-এর কোনো জায়গা নেই।" (`fs-body` 700), then "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ। তীরে ভাঙন দেখলে পরিদর্শনের ফল জানান।" and a text link "পাশের ইউনিয়নের তালিকা →". The map still shows the union's banks, with no pins |
| **Error** (the union's data is missing or corrupt) | Error banner "তালিকা খোলা যায়নি।" plus "আবার চেষ্টা করুন" and "সমস্যা থাকলে ফোন করুন: {টিমের নম্বর}" |
| **Success** | C15 after copying a link; nothing else on this screen changes data |

#### 2.1.7 Interactions
| Input | Target | Result |
|---|---|---|
| Tap | Row | Sheet opens (200 ms), row selected, pin ringed, `?p=` pushed |
| Tap | Union select | System picker → navigate to `/today/{union}` (pushed, so back returns to the previous union) |
| Tap | Language toggle | `location.replace` to the other language's page; scroll position kept via `sessionStorage` |
| Tap | Backdrop or Close | Sheet closes (160 ms); focus returns to the row; `history.back()` |
| Tap | Map | Nothing (0.11) |
| Android back / browser back | Sheet open | The sheet closes |
| Android back / browser back | No sheet | The previous page; from the first page, back to the app that opened the link (e.g. WhatsApp) |
| Keyboard | Laptop | Tab order as 2.1.8; Enter or Space on a row opens the drawer; **Esc** closes it; focus is trapped in the sheet on the phone layout, not in the drawer |
| Screen reader | Row | Reads its `aria-label` (7.5); double-tap opens |

#### 2.1.8 Accessibility
- **Language:** `<html lang="bn">`; Latin runs `lang="en"`.
- **Landmarks:** `header`, `main`, `footer`; `h1` is the headline; `h2` is the list heading and "মানচিত্র"; the rows are an `<ol>` of `<button>`s.
- **Focus order (phone):**
  1. Skip link "মূল অংশে যান" (visible on focus)
  2. Language toggle
  3. Union select
  4. Row 1 … row n
  5. "তালিকা পাঠান / প্রিন্ট করুন"
  6. "পরিদর্শনের ফল জানান"
  7. "প্রমাণ দেখুন"
- **The map** is `role="img"` with the label from 7.5 and comes after the rows in reading order. It isn't focusable.
- **Tap targets:** all ≥ 48×48 (C2 segments 56×48, rows ≥ 108 tall).
- **Large text:**
  - every fixed size is a **minimum** (`min-height`, `min-width`), never a fixed height;
  - at **130%** (Android "largest") and **200%** (Chrome text scaling) nothing clips or overlaps, and there's no horizontal scroll at 320 px (QA A6);
  - at ≥ 150% the language toggle segments grow to fit their text.
- **Contrast:** only the pairs that pass in 1.3.1.
- **Motion:** reduced motion → the sheet appears instantly.

---

### 2.2 Screen B — `/who/{stretch_id}` ("Who should I tell?")

**One question:** "Who approves this warning, and who will get it?" **One main action:** "অনুমোদনের জন্য পাঠান".

#### 2.2.1 Phone wireframe (360; demo mode)
```
y=0    C1: [← পেছনে]  সতর্কবার্তা                         [বাংলা][EN]
y=56   ▓ demo banner, sticky: "ডেমো — পুরনো তথ্য (১২ জুলাই ২০২৩)। কিছুই কাউকে পাঠানো হবে না।"  (2 lines, 76 high)
y=148  সতর্কবার্তার খসড়া                                   fs-h1 700
y=184  চর গিরিশ, পশ্চিম তীর                                 fs-h2 700
y=216  ● সবচেয়ে বেশি ঝুঁকি                                    fs-small risk-high
y=266  এসএমএস বার্তা (বদলাতে পারেন)                         fs-small 700 label
y=300  ┌ C12 textarea 328×176 (prefilled SMS_BN with the place) ┐
y=476  └──────────────────────────────────────────────────────┘
y=484  ১৭৪ অক্ষর · ৩টি এসএমএস অংশ                            fs-small slate, live
y=526  [ ▶ কণ্ঠবার্তা শুনুন ]                                  C10 secondary 328×48
y=598  কে কী করবেন                                          fs-body 700
y=636  খসড়া করেছেন            (dt fs-small slate)
       আপনি (পিআইও, কাজিপুর)   (dd fs-body 700)   [পদবী বদলান] text link
       অনুমোদন দেবেন
       ইউএনও, কাজিপুর
       যাদের কাছে যাবে
       কাজিপুর ইউনিয়নের নিবন্ধিত পরিবার ও স্বেচ্ছাসেবক
       (ডেমো: কোনো ফোন নম্বর নেই)
y≈920  অবস্থা                                               fs-body 700
       C11: ◉ খসড়া → ○ অনুমোদনের জন্য পাঠানো → ○ অনুমোদিত → ○ পাঠানো হয়েছে   (4 × 40)
y≈1128 [   অনুমোদনের জন্য পাঠান   ]                          C10 primary 328×48
       অনুমোদন ছাড়া কোনো বার্তা কারও কাছে যাবে না।               fs-small slate
```
- **First use:** if `localStorage.role` is empty, a C8 sheet "আপনার পদবী" opens first. It's a native radio list, each option 48 tall: পিআইও · ইউএনও · বাপাউবো প্রকৌশলী · এনজিও কর্মকর্তা · ইউপি চেয়ারম্যান বা সদস্য · অন্য।
- **Approver and recipients:** come from the per-union contact table (FINAL_PLAN 5.4), filled only with partners' consent. In the demo it shows **roles only, never numbers.**
- **Laptop:** the same single column, max-width 560, centred. There's no second column; this is a form.

#### 2.2.2 States
| State | What the user sees |
|---|---|
| **Default** | 2.2.1. The draft is prefilled; the counter shows characters and parts |
| **Editing** | The counter updates on every input. **More than 3 parts:** C15 "বার্তাটি {n}টি অংশে যাবে — খরচ বাড়বে। ছোট করুন।" (sending is still allowed). **Empty text on send:** C15 error "বার্তা লিখুন" and focus goes to the textarea |
| **Loading** (sending) | The button label becomes "পাঠানো হচ্ছে…", with `aria-busy="true"`. Repeat taps are ignored (an idempotency key per draft) |
| **Offline** | On send: C15 error "ইন্টারনেট নেই। খসড়া ফোনে জমা আছে; ইন্টারনেট এলে আবার চাপুন।" **There's no silent queue:** a warning must never go out late without the drafter knowing |
| **Stale / very stale** | Banner per 1.8. The approver's view shows "তালিকার বয়স: {n} দিন" in `fs-body` 700 |
| **Expired** | The send button is replaced by C15: "তালিকার মেয়াদ শেষ — নতুন তালিকা এলে খসড়া করুন।" |
| **Empty** (the URL is for a Watch place, or an unknown ID) | "এই জায়গার জন্য সতর্কবার্তা খসড়া করা যায় না — এটি 'সবচেয়ে বেশি ঝুঁকি' তালিকায় নেই।" and a link back to `/today/{union}` |
| **Error** (the server refused) | C15 error "পাঠানো যায়নি ({code})। খসড়া জমা আছে। আবার চেষ্টা করুন।" |
| **Success** | The stepper moves to step 2 (current). C15 success: "পাঠানো হয়েছে। {অনুমোদনকারী} অনুমোদন দিলে বার্তা যাবে।" The primary button becomes the secondary "তালিকায় ফিরুন" |
| **Approver view** (`?review=1`) | The SMS is read-only. Primary "অনুমোদন করুন"; secondary "ফেরত পাঠান", which needs a reason (C12, 96 tall; an empty reason gives C15 "কারণ লিখুন"). After approving, the stepper is at step 3 and there's a link "কমিউনিটি নোটিশ (PDF)": **the notice exists only from here** (U7). In the demo, C15 adds "ডেমো: আসলে কিছু পাঠানো হয়নি।" |

#### 2.2.3 Interactions
| Input | Result |
|---|---|
| Typing in the textarea | Autosaves to `localStorage.draft.{id}` every 1,000 ms |
| Back, Android or browser | Leaves without a dialog. Coming back restores the draft, with C15 "আগের খসড়া ফিরিয়ে আনা হয়েছে" |
| Tap "কণ্ঠবার্তা শুনুন" | **Cut from scope 13 Dec 2026** (no clip; the button isn't shown). Was: plays `/voices/warning_bangla.mp3`. The label changes to "■ থামান"; tapping again stops it. One audio at a time |
| Tap "পদবী বদলান" | Opens the role sheet |
| Keyboard | Tab through: back → language → textarea → voice → change role → send. Ctrl+Enter in the textarea does **not** send: sending is always an explicit button |
| Screen reader | The counter is `aria-live="polite"` (announced after 1,000 ms of no typing); the stepper uses `aria-current="step"`; success and error are announced through C15 |

#### 2.2.4 Accessibility
- **Labels:** the textarea is labelled by its visible label; the dt/dd pairs are a real `<dl>`.
- **Focus after sending:**
  - on success, focus goes to the C15 message, so TalkBack reads it;
  - on error, focus goes to the error and then the textarea.
- **Tap targets:** all ≥ 48. "পদবী বদলান" is a text link padded to 48×48 or more.

---

### 2.3 Screen C — `/field-check/{union}` ("What did you see?")

**One question:** "What did the team find at each place?" **One main action:** pick one of three answers.

#### 2.3.1 Phone wireframe (360)
```
y=0    C1: [← পেছনে]  মাঠের খবর                              [বাংলা][EN]
y=72   মাঠের খবর — কাজিপুর                                   fs-h1 700
y=116  প্রতিটি জায়গা দেখে একটি উত্তর বেছে নিন। ইন্টারনেট না থাকলেও   fs-small slate (2–3 lines)
       খবর ফোনে জমা থাকবে।
y≈212  ▒ "৩টি খবর ফোনে জমা, পাঠানো বাকি"  (C3 offline variant; only if unsent > 0)
       [  এখন পাঠান  ]  C10 secondary 328×48
y≈336  rows (C6) as on /today, but line 3 = report status:
       "এখনো খবর নেই" (slate) · "ভাঙছে · ফোনে জমা" (ink) · "স্থির · পাঠানো হয়েছে ✓" (river-deep)
```
**Sheet after tapping a row:**
```
header: place name + Close
কী দেখলেন?                                         fs-body 700
┌ [eroding icon]  ভাঙছে          ✓ ┐  C13 option 328×56 (selected: river-shallow fill, 2px river-deep)
└──────────────────────────────────┘
┌ [stable icon]   স্থির             ┐  gap 12
└──────────────────────────────────┘
┌ [barrier icon]  যেতে পারিনি        ┐
└──────────────────────────────────┘
মন্তব্য (ইচ্ছা হলে)                                   fs-small 700, 24 above
┌ C12 textarea 328×120, max 200 characters ┐
[   জমা দিন   ]                                       C10 primary 328×48, 24 above
```
- **Saved record:** `{id: uuid, stretch_id, union, pass_date, answer: eroding|stable|not_reached, note, saved_at (ISO, Asia/Dhaka), device: random id, role}`.
- **Not collected in v1:** **no name, no GPS, no photo.** Privacy, and no consent flow for them yet.
- **Laptop:** a table (#, জায়গা, উত্তর, মন্তব্য, সময়) and the button "CSV ডাউনলোড করুন". The CSV is UTF-8 with a BOM, so Excel shows the Bangla.

#### 2.3.2 States
| State | What the user sees |
|---|---|
| **Default** | 2.3.1 |
| **Loading** | None drawn (static page; IndexedDB reads take < 50 ms) |
| **Saving** | Local write; the button label shows "জমা হচ্ছে…" for at most 300 ms |
| **Saved, offline** | C15 success: "ফোনে জমা হয়েছে। ইন্টারনেট এলে পাঠানো হবে।" The row status becomes "{উত্তর} · ফোনে জমা" |
| **Synced** | The row status becomes "{উত্তর} · পাঠানো হয়েছে ✓"; the sync banner disappears when the unsent count is 0 |
| **Offline** | Saving works; "এখন পাঠান" shows C15 "ইন্টারনেট নেই — পরে পাঠানো হবে।" Sync runs on page open, on the `online` event, and on the button |
| **Stale / very stale / expired** | Banner per 1.8. **Reports are still allowed in every state:** ground truth is useful at any age |
| **Empty** | "এবারের তালিকায় কোনো জায়গা নেই। তবু ভাঙন দেখলে ইউনিয়ন পরিষদকে জানান।" |
| **Error** | Storage blocked or full: C15 error "ফোনে জমা করা যায়নি — ফোনে জায়গা খালি করুন বা পরে চেষ্টা করুন।" Nothing is lost silently. **No answer picked:** C15 error "একটি উত্তর বেছে নিন" and focus goes to the group |
| **Success** | Saved or synced, as above |

#### 2.3.3 Interactions and accessibility
- **Tap** an option to select it; tapping another moves the selection. **Arrow keys** move between options (radiogroup), **Space** selects, **Tab** leaves the group.
- **Android back** closes the sheet. **Unsaved choices are kept** in `sessionStorage` until the sheet is saved or the tab is closed.
- **Screen reader:** each option reads "{উত্তর}, {n}টির মধ্যে {i}, বাছাই করা / বাছাই করা হয়নি" (TalkBack adds position and state).
- **Focus order:** back → language → "এখন পাঠান" → rows; inside the sheet: options → comment → submit → close.
- **Sync endpoint:** `POST /api/field-reports` **doesn't exist yet** (handoff H3). Before WORTEC, "sync" means CSV export on the laptop.

---

### 2.4 `/discover/1` — the monsoon image, then "56% comes back" (booth laptop, 1280 × 720 stage)

**Step 0, the monsoon frame.** This is the idle screen at the booth.
| Element | x, y, w, h (px) | Type | Content |
|---|---|---|---|
| Headline | 32, 40, 344, ≤ 112 | `fs-display` 700 Latin, `ink` | "Monsoon clouds hide the river." |
| Body | 32, 176, 344, ≤ 150 | `fs-h1` Latin (30 lh), `ink` | "Same river, a day apart. Left: an ordinary satellite photo, 98.8% cloud. Right: radar, which sees through cloud." |
| Source | 32, 356, 344, auto | `fs-micro` `slate` | "Sentinel-2 S2A_45RYH_20250714_1_L2A · Sentinel-1 pass 20250713_S1A" |
| Optical image | 408, 80, 404, 560 | `object-fit: contain` (the file is 1063×1475, aspect 0.7207 → 403.6 × 560) | `/data/wow/s2.webp` (34,220 B) |
| Radar image | 844, 80, 404, 560 | same | `/data/wow/s1.webp` (313,228 B) |
| Image labels | 408 and 844, y 648, 404 each | `fs-small` 700 `ink` | "Optical (Sentinel-2) · 14 Jul 2025" · "Radar (Sentinel-1) · 13 Jul 2025" |
| Hint | 1248 right-aligned, y 688 | `fs-micro` `slate` | "→ next" |

The images are **a day apart, and the label says so.** Never say "same moment".

**Step 1, the 56%.**
| Element | x, y, w, h | Type | Content |
|---|---|---|---|
| Headline | 32, 40, 1216, ≤ 112 | `fs-display` 700 `ink` | The F1 variant (FINAL_PLAN 1.3), chosen on 18 Dec. Until then: "More than half the riverbank a satellite sees vanish isn't lost for good." |
| Waffle | 32, 176, 472, 472 | 10 × 10 squares of 40 × 40, gap 8 | 44 **filled `river-deep`** = stayed gone; 56 **outlined** (2 px `river-deep`, `paper` fill) = came back. Reading order left→right, top→bottom; the "came back" squares are 1–56 |
| Hero number | 568, 176, 680, 132 | `fs-hero` 700 `river-deep`, tabular | "56%" |
| Caption | 568, 324, 680, ≤ 90 | `fs-h1` `ink` | "Of 26,099 times the radar saw a riverbank lose 40 m or more in four weeks, the bank was back six months later 14,711 times." |
| Split line | 568, 438, 680, 30 | `fs-h1` `slate` | "Monsoon 61% · dry season 54%." |
| Legend | 568, 500, 680, 72 | squares 24 + `fs-small` | ■ "Stayed gone: the only retreat NadiNet counts" / □ "Came back" |
| Cause line | 568, 600, 680, ≤ 52 | `fs-small` `ink` | The one-sentence F1 result, written after 18 Dec |
| Source | 32, 688, 1216, 18 | `fs-micro` `slate` | "271 Sentinel-1 passes, 2015–2025, Jamuna (Kazipur–Chauhali). One square = 1% ≈ 261 cases. data/labels/labels_all.parquet" |

### 2.5 `/discover/2` — the replay (1280 × 720 stage)
| Element | x, y, w, h | Type | Content |
|---|---|---|---|
| Headline | 32, 32, 1216, 56 | `fs-display` 700 | "12 July 2023: which 20 places will lose land?" |
| Panel titles | 32 and 384, y 96, 320 each, 30 | `fs-h1` 700 | "NadiNet's 20" · "The usual guess" |
| Panel subtitles | 32 and 384, y 126, 320 each, 22 | `fs-small` `slate` | "ranked by the model" · "the places that eroded most recently" |
| Maps | 32 and 384, y 160, 320 × 512 each | C5 style; the whole reach is fitted (geographic aspect 0.54 → about 277 × 512) | 20 pins each, as **14 px dots with no digits** (4.3): outlined (2 px `ink`, `paper` fill, 2 px halo) at step 0; the hits fill `risk-high` at step 1 |
| Timeline | 736, 160, 512, 56 | track 512×8 `river-shallow` at y 184; marker a 24 px `river-deep` circle | "12 Jul 2023" left / "5 Aug 2023" right (the forecast's target pass: `target` in predictions/2023-07-12.json), `fs-small` |
| Counter A | 736, 240, 512, 164 | label `fs-h1` 700 + `fs-hero` `river-deep` | "NadiNet" / "9/20" |
| Counter B | 736, 420, 512, 164 | label `fs-h1` 700 + `fs-hero` `ink` | "The usual guess" / "0/20" |
| Caption | 736, 600, 512, ≤ 78 | `fs-small` `ink` | "Filled = the bank there really lost 40 m or more within 4 weeks. On an average test day NadiNet gets about 8 of 20; the usual guess, under 1." |

**Step 2 ("All 65 test days").** The maps and counters are replaced by one chart:
- **Plot area:** x 32–1248, y 112–600. **x** = the 65 test dates in order; **y** = hits out of 20 (0–20, gridlines at 0, 5, 10, 15 and 20, 1 px `river-shallow`).
- **Points:** NadiNet = 10 px filled `river-deep` dots; the usual guess = 10 px `ink` outlined dots.
- **Marks:** 12 Jul 2023 gets a 1 px `ink` vertical line labelled "12 Jul 2023 (shown before)". Two dashed means: NadiNet 8.46 and the usual guess 0.82.
- **Caption** (y 624, `fs-h1`): "NadiNet tied or beat the usual guess on 64 of 65 days. It lost once: 17 Oct 2025, 5 vs 6."
- **Point labels:** none. Exact values appear on focus or hover in a C15-style line under the chart; there are **no hover-only tooltips**.

### 2.6 `/evidence`
- **Layout:** one column, 720 wide on the laptop (x 280–1000) and 328 on the phone. English, with a 3-line Bangla summary at the top in Bangla mode.
- **Sections, in order:**
  1. "What we tested" (pre-registered, test years scored once on 2026-10-06, rev `df83b06`)
  2. **The numbers table**, generated from `src/claims.py`, never typed in:
     - Precision@20: 42.3% vs 4.1% (difference +38.2 points, CI +30.6 to +46.7)
     - Spatial hold-out: 36.1% vs 4.8%
     - Brier: 0.041 vs 0.052
     - Median bank error: 20 m, 90th percentile 499 m
  3. The 65-day chart (2.5 step 2)
  4. "What this does not show" (from `docs/LIMITATIONS.md`)
  5. Links: `VALIDATION.md`, `test_runs.log`, the code
- **States:**
  - Default.
  - Offline: cached by the SW if visited; otherwise the browser's offline page.
  - There's no loading, empty or error state beyond Next.js's own, because the page is static.
- **Phone:** the chart becomes 328 × 240 with x labels only at the year boundaries.

---

## Part 3 — Paper

### 3.0 v2 paper rules (12 Dec 2026): these override the numbers below wherever they differ
The v2 build request set stricter paper rules. They are what `app/src/app/(print)/print.css`, `scripts/gen_brief.py` and the gate `scripts/check_print.mjs` implement:

| Rule | v2 value | Was (below) | How it's checked |
|---|---|---|---|
| Paper | **90 gsm minimum**, A4, uncoated | 80 gsm (70 must pass) | Printing instruction (3.4); a PDF can't check paper |
| Bangla headline | **24 pt minimum** (brief title 24 pt; notice headline 40 pt) | brief title 22 pt | `check_print.mjs`: the h1's computed size |
| Bangla body | **14 pt minimum**: every Bangla word, including table header, reason line, checkbox labels, map labels, QR captions and the digits in the discs | 13 pt minimum | `check_print.mjs`: every Bangla text node, SVG text scaled to print size |
| Lines | **≥ 2 pt** everywhere: rules, table lines, checkbox borders, disc rings, the map frame and bank lines. CSS borders are **3 px (2.25 pt)**, because Chrome floors border widths to whole pixels and "2pt" prints as 1.5 pt | ≥ 1 pt | `check_print.mjs`: computed borders and SVG stroke widths |
| QR codes | Symbol **≥ 30 mm** without its quiet zone (38.5 mm with it), ECC M, version 3, URL ≤ 42 bytes (`/f/NN`, `/t/NN` short paths) | 25 mm on the brief | `check_print.mjs` measures the symbol |
| Ink | 100% black, as before | same | `check_print.mjs`: every computed colour and SVG fill/stroke is #000 or #fff |
| Nothing cut off | No sheet's content overflows A4; nothing crosses the 15 mm margins | — | `check_print.mjs` |
| Very stale, on paper | One line in a 2 pt box, 18 pt 700: "সতর্কতা: এই তালিকা {n} দিন পুরনো" | — | Shown by the page's own date check on the day it's printed |
| Rows per page | Packed by measured height, not a fixed count. Budgets assume the worst case (demo/draft line and very-stale box both present), so the fresh demo brief for Gohaliabari puts 3 places on page 1 and 2 on page 2 | max 6 rows | `gen_brief.py` wrap model (fitted to Chromium on all 1,707 distinct strings; never under-counts) + `check_print.mjs` |
| Notes | 3 lines: not-safe line, approval line, skill line. "ইন্টারনেট না থাকলে এই কাগজই তালিকা" was dropped for space | 4 lines | — |

### 3.1 Rules for every printed page
| Property | Value | Why |
|---|---|---|
| Paper | A4 (210 × 297 mm), **80 gsm** uncoated office paper. It must also pass on **70 gsm** | 70–80 gsm is what upazila and union offices stock. |
| Ink | **100% black (K) only.** No colour, no grey text, no tints behind text | Cheap lasers and inkjets dither grey into dots, and dotted Bangla is unreadable. |
| Margins | **15 mm on all sides. No bleed** | Office printers can't print within about 4–5 mm of the edge. (Posters from a print shop keep their 3 mm bleed: FINAL_PLAN 6.4.) |
| Type scale (pt, exactly seven) | **9** (Latin only: IDs, footer) · **13** (Bangla minimum) · **14** (body) · **18** (section heads; notice info lines) · **22** (brief title) · **24** (notice actions) · **40** (notice headline) | |
| Bangla minimum | **13 pt, no exceptions.** At 13 pt the headstroke height is 2.85 mm and ু reaches 1.05 mm below the baseline (measured from the font outlines) | 0.3 |
| Leading | Bangla 1.5× the size (13 pt → 19.5 pt); Latin 1.25× | The 1.403 em line box (1.2.1) plus room for a pen. |
| Lines | **≥ 1 pt (0.35 mm).** Bank lines 2 pt; pictograms 2.5 pt; checkboxes 1 pt, 5 × 5 mm. **No hairlines** | Lines under 0.5 pt vanish on a low-toner laser and on photocopies. |
| QR codes | ECC **M**; quiet zone 4 modules on every side; encoded URL **≤ 42 bytes**, so it fits version 3 (29 modules). The brief's codes are **25 mm** (module 0.86 mm); the notice's is **30 mm** (module 1.03 mm) | Scannable by a cheap Android camera at 20–40 cm. |
| Fonts | Noto Sans Bengali and Noto Sans, embedded as subsets | |
| Rendering | **Headless Chromium print-to-PDF** from print CSS, not ReportLab | Chromium shapes Bangla conjuncts correctly; ReportLab's default text engine doesn't. This is U2's "browser-rendered". |
| PDF size | Brief ≤ 150 KB, notice ≤ 200 KB | Opens on a phone over 3G (2.1.5). |
| Scale | Designed for **Actual size**. Under "Fit to page" (97%), 13 pt becomes 12.6 pt, so the test in 3.4 prints both ways | |
| Tier in print | Highest = a **black disc with white digits**; Watch = a **white disc with a 1 pt black ring** and black digits. Discs are 7 mm with 12 pt 700 digits | Shape, not colour (principle 3). |

### 3.2 Output 1 — Official brief (A4 portrait, Bangla, one union per page)
Coordinates are in mm from the top-left corner of the sheet. The content box is x 15–195, y 15–282.

| Element | x | y | w × h | Type | Content |
|---|---|---|---|---|---|
| Title | 15 | 15 | 180 × 11 | 22 pt 700 | "নদীনেট — {ইউনিয়ন} ইউনিয়ন, {উপজেলা}" |
| Pass line | 15 | 27 | 180 × 7 | 14 pt | "স্যাটেলাইট ছবি: {তারিখ} · পরের আপডেট: আনুমানিক {তারিখ}" |
| Stale line (only when stale or very stale) | 15 | 34 | 180 × 7 | 14 pt 700, in a 1 pt box when very stale | "এই তালিকা {n} দিন পুরনো" |
| Rule | 15 | 42 | 180 × 1 pt | — | — |
| Instruction | 15 | 46 | 180 × 10 | 18 pt 700 | "এই দুই সপ্তাহে আগে এই জায়গাগুলো পরিদর্শন করুন" |
| Map | 15 | 60 | 56 × 140 | bank lines 2 pt; discs 7 mm; labels 13 pt; 1 km scale bar 2 pt; north arrow "উ" | The union's banks, discs 1…n (1.9 print rules) |
| Table header | 77 | 60 | 118 × 8 | 13 pt 700; 1 pt rule under it | "#" (x 77–85) · "জায়গা ও কারণ" (x 87–163) · "পরিদর্শনের ফল" (x 165–195) |
| Table rows | 77 | 68 + 22·(i−1) | 118 × 22 each, **max 6 rows**; 1 pt rule between rows | — | **#:** disc 7 mm at x 77. **Place:** 14 pt 700, "{গ্রাম}, পশ্চিম তীর" (or union + km). **Line 2:** 13 pt, tier word + top reason (wraps to 2 lines max). **Line 3:** 9 pt Latin, stretch ID. **Result:** three 5 × 5 mm boxes stacked 7 mm apart at x 165, labels 13 pt: "ভাঙছে", "স্থির", "যেতে পারিনি" |
| Report text | 15 | 206 | 114 × 26 | 14 pt 700 + 14 pt | "পরিদর্শনের ফল {তারিখ}-এর মধ্যে জানান" / "QR স্ক্যান করুন, বা ফোন করুন: {নম্বর}" (the date = pass date + 12 days) |
| QR 1 → `/field-check/{union}` | 136 | 206 | 25 × 25 | caption 13 pt at y 233 | "মাঠের খবর" |
| QR 2 → `/today/{union}` | 170 | 206 | 25 × 25 | caption 13 pt at y 233 | "অনলাইন তালিকা" |
| Notes | 15 | 244 | 180 × 28 | 13 pt; first line 700 | "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।" / "জনসাধারণের কাছে সতর্কবার্তা যায় শুধু অনুমোদিত কর্মকর্তার মাধ্যমে।" / the skill line (7.6 `footer.skill`) / "ইন্টারনেট না থাকলে এই কাগজই তালিকা।" |
| Footer | 15 | 276 | 180 × 6 | 9 pt Latin | `NadiNet · pass {pass_id} · printed {YYYY-MM-DD} · page {i}/{n} · {repo URL}` |

- **More than 6 places:** they continue on page 2. Page 2 repeats the title, pass line and table header, with no map, and rows start at y 60.
- **Expired list:** the generator **refuses** and writes "এই তালিকার মেয়াদ শেষ" to the screen instead (1.8).
- **The gaps between QR codes are 9 mm,** which is more than two 3.4 mm quiet zones, so the codes don't touch.

### 3.3 Output 2 — Approved community notice (A4 portrait only; 0.8)
It's generated **only from an approved warning** (2.2.2, approver view). Coordinates are in mm.

| Element | x | y | w × h | Type | Content |
|---|---|---|---|---|---|
| Headline | 15 | 15 | 180 × 38 | 40 pt 700, 2 lines max, leading 1.35 | "{গ্রাম}-এর নদীতীরে ভাঙনের ঝুঁকি বেশি" |
| Drawing | 15 | 58 | 180 × 76 | line art 2.5 pt; labels 18 pt | The river, the bank, houses, and the warned stretch marked with a 4 pt bracket labelled "এই অংশ". Drawn per village from the map geometry, simplified: **no satellite image** (it would be grey dots on paper) |
| Actions 1–3 | 15 | 140, 164, 188 | 180 × 22 each | pictogram 20 × 20 mm at x 15 (2.5 pt lines); text at x 41–195, 24 pt 700 | 1: "মালামাল ও গবাদিপশু সরানোর প্রস্তুতি নিন" · 2: "তীরের কিনারা থেকে দূরে থাকুন" · 3: "ইউনিয়ন পরিষদের নির্দেশনা মেনে চলুন" |
| Approval | 15 | 214 | 180 × 9 | 18 pt | "অনুমোদন: {পদবী}, {উপজেলা} · {তারিখ}" |
| QR → `/today` for the union (`/t/NN`; the voice clip is cut from scope, 13 Dec 2026) | 15 | 228 | 30 × 30 | caption 14 pt at y 260 | "স্ক্যান করে দেখুন" |
| Phone lines | 55 | 228 | 140 × 28 | 18 pt 700, two lines | "ফোন করুন: {নম্বর}" / "ভাঙন দেখলে জানান: {ইউপি অফিসের নম্বর}" |
| Caution line | 15 | 266 | 180 × 9 | 18 pt 700 | "অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন।" |
| Footer | 15 | 276 | 180 × 6 | 14 pt | Demo: "উদাহরণ — পুরনো তথ্য ({তারিখ}), আসল সতর্কবার্তা নয়"; live: "নদীনেট · {তারিখ}" |

- **No percentages, no model talk, no stretch IDs** (FINAL_PLAN 5.5).
- **Phone numbers use Bengali digits.**
- **The caution line replaces "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ":** the community never sees a list, so a sentence about "the list" means nothing to them (Part 8).
- **The pictograms are drawn for this project,** not taken from stock. Each is tested in Part 6 and round 0. If fewer than 2 of 3 people name one correctly, it's redrawn.

### 3.4 Print test (a gate before round 0 on 27 Dec, and again before printing on 17 Jan)
| Factor | Levels |
|---|---|
| Printer | **A:** an office mono laser. **B:** a cheap home or office inkjet, the kind found at a union parishad. **C:** a photocopy of A's print (offices copy briefs) |
| Light | **Good:** ≥ 300 lux (office desk). **Poor:** about 50 lux (one bulb, evening). Measured with a phone lux-meter app held at the page, and the reading recorded |
| Scale | Actual size, and Fit to page (97%) |
| Readers | The 2 native speakers from round 0. The brief is read at 40 cm; the notice headline and actions at 1.5 m (as if pinned to a wall) |

**It passes only if every cell passes** (3 prints × 2 lights):
1. Both readers read **every Bangla word aloud with 0 errors** on names, dates and actions, and ≤ 1 hesitation per page.
2. **Each QR scans in ≤ 3 s** on 2 phones (one of them an Android phone costing ≤ ৳15,000) in both lights.
3. The checkboxes take a ballpoint tick without bleeding.
4. The bank lines and discs are visible on the photocopy.

**Record:** one sheet per cell, with a photo of the print in that light. A failed cell means fix (size, weight or wording) and reprint that cell.

---

## Part 4 — `/discover` motion and the 45-second demo

### 4.1 The monsoon frame (step 0 of `/discover/1`)
- **Static: no motion, no sound.** It's the booth's idle screen.
- **Idle reset:** after **90 s with no key press**, any `/discover` screen cross-fades (400 ms) back to step 0, ready for the next judge.

### 4.2 "56% comes back" (step 0 → step 1)
| Start (ms) | Element | Change | Duration | Easing |
|---|---|---|---|---|
| 0 | All 100 squares | opacity 0 → 1, all filled `river-deep` | 300 | ease-out |
| 600 + 15·(i−1), i = 1…56 | Square i | fill `river-deep` → `paper` (the 2 px outline stays) | 200 each | linear |
| 1,625 | Hero "56%" and caption | opacity 0 → 1; translateY 8 → 0 px | 400 | ease-out |
| 2,025 | Split line, legend, cause line | opacity 0 → 1 | 300 | ease-out |
| **2,325** | **End** | — | — | — |

- **What it shows:** the squares *emptying* is the land coming back. The 44 that stay filled are all that NadiNet counts.
- **No count-up on the number:** it appears whole.
- **Reduced motion:** the final frame at 0 ms.

### 4.3 Replay (step 0 → step 1 of `/discover/2`)
| Start (ms) | Element | Change | Duration | Easing |
|---|---|---|---|---|
| 0 | Timeline marker | x 0 → 512 px | 1,200 | ease-in-out |
| 0, 300, 600, 900, 1,200 | Date label above the marker | 12 Jul → 18 Jul → 24 Jul → 30 Jul → 5 Aug 2023 | instant | — |
| 1,200 + 80·(k−1), k = 1…9 | NadiNet hit pin k (in rank order) | fill none → `risk-high`; scale 1 → 1.3 → 1 | 240 each | ease-out |
| 2,080 | Counters | "–/20" → "9/20" and "0/20" (cross-fade) | 300 | linear |
| **2,380** | **End** | — | — | — |

- **Step 1 → step 2:** 200 ms cross-fade. **Reduced motion:** final frames.
- **Pins on `/discover/2`** are **14 px dots with no digits**: the whole 75 km reach is too small at 512 px for numbered 28 px pins.

### 4.4 Keys (booth laptop and clicker)
| Key | Action |
|---|---|
| → · Space · PageDown (clicker "next") | Next step |
| ← · PageUp (clicker "back") | Previous step (jumps to the step's final frame; no reverse animation) |
| Home | `/discover/1` step 0 |
| End | `/discover/2` step 2 |
| B or . (clicker "blank") | Blank the screen to `paper`; any key returns |
| F | Toggle full screen |

### 4.5 The 45-second demo, second by second (script from FINAL_PLAN 6.2)
| Time | Presenter says (summary) | Phone (in the judge's hand) | Laptop | Transition | Spoken cue (no sound effects) |
|---|---|---|---|---|---|
| 0–6 s | The monsoon problem | `/today/{union}` open, held by the presenter | `/discover/1` step 0 (cloud vs radar) | — | Gesture at the cloudy image on "clouds" |
| 6–16 s | "This is what we give them…" | The judge taps row 1 → the sheet opens | unchanged | sheet 200 ms | "Tap number one." |
| 16–23 s | Print → draft → approval | The presenter shows the approval chain ("Who does what": drafts → must approve → reaches) | unchanged | — | Hands over the brief, then the notice |
| 23–28 s | Honesty moment: "It will be wrong, often. When the tool disagrees with the officer, the officer is heard." | Back with the judge | unchanged | — | Eye contact; no screen change |
| 28–36 s | "Why trust the list?" | — | **Press 1** at 28 s → the 56% sequence (2.3 s, done by about 30.3 s) | 4.2 | "Every square that empties, the land came back." |
| 36–42 s | "Tested on years it never saw…" | — | **Press 2** at 36 s → `/discover/2` (200 ms); **press 3** at 37.5 s → replay (2.4 s, done by about 39.9 s) | 4.3 | "Filled means it really lost land." |
| 42–45 s | "Not a dashboard…" | — | holds on 9/20 | — | Points to the notice |
| after | — | The presenter takes the phone back and taps Close | **Home** | 400 ms | — |

**Three key presses in total.** Rehearse them with the real clicker (QA I6).

---

## Part 5 — Design QA checklist (pass/fail; nothing ships with a fail)

| ID | Check | How it's measured | Pass |
|---|---|---|---|
| **V1** | Only the 7 colours | Script: collect every computed `color`, `background-color`, `border-color`, `fill` and `stroke` across all screens × states (Playwright) | ⊆ the 7 hex values + `ink` alpha |
| **V2** | Only the 7 sizes and 6 spacings | The same script for `font-size`, `margin`, `padding` and `gap` | ⊆ the tokens (component sizes in 1.5 excepted) |
| **V3** | Wireframes match | Screenshots at 320, 360, 412 and 1280 for every screen × state, compared by a person against Part 2 | Place 1's row bottom ≤ 560 px at 360 × 560, default state |
| **V4** | Bangla shapes correctly | The shaping string (1.2.2) on 3 phones (one ≥ 4 years old), laptop Chrome and both PDFs; a native speaker signs | 0 broken clusters |
| **V5** | Tiers without colour | Screenshots desaturated, plus Chrome's deuteranopia and protanopia emulation | Highest and Watch told apart by 3 people, 3 of 3 |
| **V6** | Map legibility | Script: minimum pin centre distance after offsets; label boxes don't intersect | ≥ 30 px; 0 intersections |
| **S1** | Every state exists | A screenshot per cell of screens × 2.0.2 states, from fixtures | Every cell present or marked N/A **in this spec** |
| **S2** | Freshness thresholds | Fixtures at age 14, 15, 24, 25, 28, 29 days | fresh, stale, stale, very stale, very stale, expired |
| **S3** | Expired blocks | Expired fixture: open `/who`, run the brief generator | Draft blocked with a message; no PDF |
| **S4** | Offline after the first visit | Open once online, then airplane mode: reload, open a sheet, change union (a cached one), save a field report | All work; uncached unions show the offline banner |
| **S5** | Demo labelling | Demo build: every screen and both PDFs | Demo banner or footer present on 100% |
| **I1** | Back closes the sheet | Android button, Android gesture, desktop Chrome back: 3 times each | 9 of 9 |
| **I2** | No hidden gestures | Long-press and swipe on every control | Nothing app-specific happens |
| **I3** | Drafts survive | Type, press back, return; and kill the browser and return | Text restored both times |
| **I4** | Reports survive | Save offline, force-stop Chrome, reopen; then go online | Kept; then synced (or exported) |
| **I5** | Keyboard only | Complete T1–T4 and T7 with Tab, Enter, Space, Esc and arrows | Done; focus visible at every step |
| **I6** | Booth keys | The real clicker: →, ←, PageDown, PageUp, Home, End, B; the 90 s idle reset | All behave as in 4.4 |
| **C1** | Bangla proofread | 2 native speakers sign each string ID in 7.6 | 100% signed |
| **C2** | Forbidden words | Grep the built pages and PDFs for LOW, safe, "নিরাপদ" (allowed only in `footer.notsafe` and the SMS's "নিরাপদ স্থানে"), "will move" | 0 unlisted hits |
| **C3** | No model numbers on field screens or paper | Grep for `%` and probabilities in field pages and PDFs | 0 hits (the skill line uses "২০টির মধ্যে ৮টিতে") |
| **C4** | `/discover` and `/evidence` numbers are generated | A script compares the displayed numbers with `src/claims.py` and the parquet command | All match |
| **C5** | No guessed village names | Fixture with an unchecked stretch | Shows "{ইউনিয়ন}, কিমি {km}" |
| **C6** | One date format, the right digits | Grep the rendered Bangla pages for `[0-9]` outside `lang="en"` | 0 hits |
| **C7** | SMS part counter | Unit test: 70 → 1, 71 → 2, 134 → 2, 135 → 3, 174 → 3 | All correct |
| **A1** | Automated accessibility | axe-core on every screen × state | 0 serious or critical |
| **A2** | Tap targets | Script: the bounding box of every `a`, `button`, `input`, `select`, `textarea` and `[role=radio]` at 360 px | All ≥ 48 × 48 |
| **A3** | Screen reader in Bangla | TalkBack with Google TTS Bangla (bn-BD) on a real phone: T1, T2, T4, T7 | Every element announced in Bangla in the 2.x focus order; tasks completed |
| **A4** | Contrast | Script: computed text/background pairs | Every pair is in 1.3.1 and passes |
| **A5** | Reduced motion | Playwright `reducedMotion: 'reduce'` | All transition durations 0 |
| **A6** | Large text | Root font-size 20.8 px (130%) and 32 px (200%) at 320 and 360 px, plus a real phone at "largest" | No clipping or overlap; `scrollWidth ≤ viewport` |
| **A7** | Reflow | Laptop at 400% zoom (1280 → 320 CSS px) | Single column, no horizontal scroll |
| **A8** | Language tags | Script: `html[lang=bn]` on Bangla pages; every Latin run `lang="en"` | 100% |
| **R1** | Print sizes | `scripts/check_print.mjs` | Bangla headline ≥ 24 pt; all other Bangla ≥ 14 pt; Latin IDs ≥ 9 pt (v2, 3.0) |
| **R2** | Print ink and lines | `scripts/check_print.mjs` | Only black and white; every line ≥ 2 pt; QR symbol ≥ 30 mm; nothing cut off (v2, 3.0) |
| **R3** | QR codes | Measured size, ECC level, URL length | ≥ 25 / 30 mm, M, ≤ 42 bytes |
| **R4** | Print test | 3.4 | Every cell passes |
| **R5** | PDF files | Size; fonts embedded (`pdffonts`) | Brief ≤ 150 KB, notice ≤ 200 KB; all fonts embedded |
| **P1** | **Speed: place 1 on screen** | Playwright + CDP, cold cache, median of 5. **Profile 3G:** 1.6 Mbit/s down, 768 kbit/s up, 300 ms RTT, CPU 4× slower. **Profile slow 3G:** 400 / 400 kbit/s, 400 ms RTT, CPU 4× | **≤ 3.0 s on 3G; ≤ 5.0 s on slow 3G** |
| **P2** | **First-visit weight** | The sum of `encodedDataLength` for every response on first load | **≤ 36 KB** (≤ 75 KB with the fallback font). The brief's limit is 100 KB |
| **P3** | Per-asset budgets | As P2, per type | HTML ≤ 16, JS ≤ 12, data ≤ 2, map ≤ 6 KB (all gzipped) |
| **P4** | Offline | S4 | Pass |
| **P5** | No breakage at 320 px | A6 + V3 at 320 | `scrollWidth ≤ 320`; nothing clipped |
| **P6** | A real cheap phone | A 2 GB RAM Android phone on a phone hotspot, stopwatch, 3 runs | Place 1 visible ≤ 3 s, median |
| **P7** | Booth endurance | `/discover` looping 30 min with wifi off | No crash; memory growth < 50 MB (Chrome task manager) |

---

## Part 6 — Prototype and the 3-user test (planned; **not done**)

### 6.1 What gets built
- **A clickable static-HTML prototype**, written as the first version of the real field pages (1.12):
  - `/today` for one union, with the sheet;
  - `/who`;
  - `/field-check`.
- **Data:** the real 12 Jul 2023 top 20. Until U1 exists, the unions are assigned by hand from the map, and every screen says "প্রোটোটাইপ".
- **Paper:** the brief and the notice are printed from the prototype's print CSS, at the real sizes in Part 3.
- **Why not Figma:** the connector failed here (0.5). An HTML prototype on a real phone also tests real fonts, real tap sizes and the real back button.
- **Build:** 16–17 Dec, about 1 day. It's reused as the start of U4, so U4 shrinks from 3.5 to 3 days (net cost about 0.5 day).

### 6.2 Who
- **3 people, 19–20 Dec.** Ideally 1 in the target role (an upazila or NGO officer) and 2 Bangla-literate adults aged 35 or over who aren't engineers and aren't on the team.
- **Consent first,** using the same form as FINAL_PLAN 7.3.
- **Honest limit:** stand-in users test **reading and navigation**, not whether an officer would act on the list. Rounds 1–2 test that.

### 6.3 Tasks and probes
- **Tasks:** T1–T7 exactly as worded in FINAL_PLAN 7.3. T5 and T6 use the paper.
- **Five extra probes:**
  1. "এই তালিকা কবেকার?" Can they read the freshness line?
  2. The three field-check glyphs, shown without labels: "এটা কী বোঝাচ্ছে?"
  3. Do they try to drag the sheet down? (observed, not asked)
  4. Do they find the map, and do they understand that pin numbers match rows?
  5. The SMS part counter: "এই সংখ্যার মানে কী?"

### 6.4 Records
- The FINAL_PLAN 7.3 observer sheet, plus a **design-issue log**: screen · element · what happened · severity (blocker / major / minor) · participant.

### 6.5 Decision rules (fixed now, before anyone is tested)
| Observation | Action before code (21 Dec) |
|---|---|
| Any blocker, seen once | Fix it |
| A task failed by ≥ 2 of 3 | Redesign that screen; retest with 1 new person |
| Drag-down tried by ≥ 2 of 3 | Add drag-to-dismiss (v1.1) |
| A glyph named by < 2 of 3 | Text-only options in C13 |
| The freshness line misread by ≥ 2 of 3 | Rewrite it; it gets proofread again |
| The counter misunderstood by ≥ 2 of 3 | Replace it with "{p}টি এসএমএস খরচ" |

- **Output:** a "Part 6 results" section added to this file, with each rule's outcome and the spec bumped to **v1.1**. U4 code starts only after that.
- **Not used for claims.** The usability claims in FINAL_PLAN 5.8 rest on round 2 only.

---

## Part 7 — Handoff

### 7.1 Token inventory (copy as-is)
```css
:root {
  color-scheme: light;
  /* colour: exactly 7 */
  --c-ink: #1B1F23;
  --c-slate: #56606B;
  --c-paper: #FFFFFF;
  --c-river-shallow: #DDEBF3;
  --c-river-deep: #0B4F6C;
  --c-risk-high: #A3161A;
  --c-caution: #F4C542;
  --c-backdrop: rgba(27, 31, 35, 0.40);   /* ink, alpha */
  --c-shadow:   rgba(27, 31, 35, 0.16);   /* ink, alpha */

  /* type: exactly 7 sizes */
  --fs-micro: 0.8125rem;  /* 13 px, Latin only */
  --fs-small: 1rem;       /* 16 */
  --fs-body: 1.125rem;    /* 18 */
  --fs-h2: 1.25rem;       /* 20 */
  --fs-h1: 1.5rem;        /* 24 */
  --fs-display: 2.5rem;   /* 40, laptop only */
  --fs-hero: 7.5rem;      /* 120, laptop only, digits */
  /* line heights: Bangla / Latin */
  --lh-bn-small: 1.625rem;   --lh-en-micro: 1.125rem;  --lh-en-small: 1.375rem;
  --lh-bn-body: 1.875rem;    --lh-en-body: 1.625rem;
  --lh-bn-h2: 2rem;          --lh-en-h2: 1.75rem;
  --lh-bn-h1: 2.25rem;       --lh-en-h1: 1.875rem;
  --lh-bn-display: 3.5rem;   --lh-en-display: 3rem;
  --lh-bn-hero: 8.25rem;     --lh-en-hero: 7.5rem;
  --font-bn: "Noto Sans Bengali", "Noto Sans Bengali UI", "Kohinoor Bangla", "Bangla Sangam MN", "Nirmala UI", "Vrinda", sans-serif;
  --font-en: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;

  /* spacing: exactly 6 */
  --s-1: 4px; --s-2: 8px; --s-3: 12px; --s-4: 16px; --s-5: 24px; --s-6: 32px;

  /* fixed component sizes */
  --tap-min: 48px; --bar-h: 56px; --bar-h-lg: 64px; --btn-h: 48px; --opt-h: 56px; --row-min: 72px;
  --icon: 24px; --icon-sm: 20px; --radius: 4px; --radius-sheet: 12px;
  --border: 1px; --border-strong: 2px; --focus-w: 3px; --focus-off: 2px; --halo: 2px;

  /* motion */
  --t-press: 100ms; --t-sheet-in: 200ms; --t-sheet-out: 160ms;
  --ease-sheet: cubic-bezier(0.2, 0, 0, 1);
}
:lang(bn) { letter-spacing: 0; word-break: normal; overflow-wrap: break-word; hyphens: manual; font-style: normal; }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition-duration: 0ms !important; animation-duration: 0ms !important; } }
```

### 7.2 Component inventory
| ID | Component | Props | States | Used on |
|---|---|---|---|---|
| C1 | TopBar | `mode: home \| sub`, `title?` | default | all field screens |
| C2 | LanguageToggle | `lang: bn \| en` | default, focus, pressed | all field screens |
| C3 | Banner | `kind: offline \| stale \| verystale \| expired \| demo \| error`, `text` | — | all |
| C4 | UnionSelect | `unions[]`, `selected[]`, `multi: bool` | default, focus, open | `/today` |
| C5 | LineMap | `banks`, `pins[{rank, tier, xy}]`, `selected?`, `variant: phone \| laptop \| print \| reach` | default, selected-pin | `/today`, brief, `/discover/2` |
| C6 | PlaceRow | `rank, place, tier, reason, status?` | default, focus, pressed, selected, expired | `/today`, `/field-check` |
| C7 | RankBadge / TierMarker | `rank, tier` | Highest, Watch, expired (`slate`) | C6, C5, brief |
| C8 | Sheet | `title`, `variant: bottom \| drawer` | closed, opening, open, closing | `/today`, `/field-check`, `/who` (role) |
| C9 | Sparkline | `series[12]`, `summary` | default, no-data ("তথ্য নেই") | sheet |
| C10 | Button | `kind: primary \| secondary \| link`, `icon?`, `busy?` | default, focus, pressed, busy | all |
| C11 | StatusStepper | `step: 1–4` | per step: done, current, todo | `/who` |
| C12 | TextArea | `label, value, max?, counter?` | default, focus, over-limit | `/who`, `/field-check` |
| C13 | OptionGroup | `options[3], value?` | none-selected, selected, error | `/field-check` |
| C14 | Footer | — | default | `/today` |
| C15 | InlineStatus | `kind: success \| error \| info`, `text` | — | all |
| C16 | Skeleton | `rows: 3` | — | `/today` laptop multi-union |

### 7.3 Screen inventory
| Route | States to build (2.0.2) | N/A by spec | QA |
|---|---|---|---|
| `/today/{union}` | default, offline-cached, stale, very stale, expired, empty, error, success (copy link) | phone loading (static), offline-never-opened (browser's page) | V3–V6, S1–S5, I1, I2, I5, A1–A8, P1–P6 |
| `/today?u=` (laptop) | the above, plus loading (C16) and slow | — | same |
| `/who/{id}` | default, editing, loading, offline, stale, very stale, expired, empty (not allowed), error, success, approver | — | S3, I3, C7, A3 |
| `/field-check/{union}` | default, saving, saved-offline, synced, offline, stale, empty, error | loading (static) | I4, A3 |
| `/discover/1` | step 0, step 1, reduced-motion, blank | offline (it runs offline), empty, error | I6, P7, C4 |
| `/discover/2` | step 0, 1, 2, reduced-motion, blank | same | I6, P7, C4 |
| `/evidence` | default, offline-cached | empty, error (static) | C4, A1 |
| Brief PDF | fresh, stale, very stale; expired = refused | — | R1–R5 |
| Notice PDF | demo, live | — | R1–R5 |

### 7.4 Interaction inventory
| Screen | Element | Event | Result | History |
|---|---|---|---|---|
| all field screens | Language toggle | click | Load the other language's page; restore the scroll position | `replace` |
| all field screens | Back (C1) | click | `history.back()`, or the parent route if there's no history | pop |
| all | Skip link | click | Focus `main` | — |
| `/today` | Union select | change | Go to `/today/{union}` | push |
| `/today` | Row | click / Enter / Space | Open sheet; select row; ring pin | push `?p=` |
| `/today` | Sheet Close / backdrop / Esc | click / key | Close; focus returns to the row | pop |
| `/today` | `popstate` with a sheet open | — | Close the sheet | — |
| `/today` | Send/print | click | Open the 2-option sheet | push |
| `/today` | "PDF ব্রিফ খুলুন" | click | Open the PDF in a new tab | — |
| `/today` | "লিংক পাঠান" | click | `navigator.share`, else copy + C15 | — |
| `/today` | Field report | click | Go to `/field-check/{union}` | push |
| `/today` laptop | PDF / CSV / copy link | click | Download / download / copy + C15 | — |
| `/who` | Textarea | input | Counter update; autosave after 1,000 ms | — |
| `/who` | Voice | click | Play / stop | — |
| `/who` | Change role | click | Role sheet | push |
| `/who` | Send | click | Validate → POST (live) or local advance (demo) → C15 | — |
| `/who` approver | Approve / Send back | click | Advance step / require a reason | — |
| `/field-check` | Row | click | Open the report sheet | push `?p=` |
| `/field-check` | Option | click / arrows / Space | Select | — |
| `/field-check` | Save | click | IndexedDB write → C15; row status updates | pop (closes sheet) |
| `/field-check` | Send now / `online` / page open | click / event | Sync the unsent reports | — |
| `/discover` | Keys in 4.4 | keydown | Step change, blank, full screen | `replace` (`#step`) |
| `/discover` | 90 s idle | timer | Reset to `/discover/1` step 0 | `replace` |
| all | Long-press, swipe | — | **No app handler** (2.0.4) | — |

### 7.5 Accessibility inventory (screen-reader labels)
| Element | `aria-label` / role (Bangla mode) |
|---|---|
| Skip link | "মূল অংশে যান" |
| Language group | `radiogroup` "ভাষা"; segments "বাংলা" and "English" (`lang="en"`) |
| Back | "পেছনে" |
| Close | "বন্ধ করুন" |
| Union select | "ইউনিয়ন বেছে নিন" |
| Place row | "{rank} নম্বর, {place}, {tier}, {top reason}" (the badge, marker and chevron are `aria-hidden`) |
| Row in `/field-check` | "{rank} নম্বর, {place}, {report status}" |
| Map | `img`: "মানচিত্র: {ইউনিয়ন} ইউনিয়নের নদীতীর। তালিকার {n}টি জায়গা নম্বর দিয়ে দেখানো।" |
| Sparkline | `aria-hidden`; the summary text is read |
| Sheet | `dialog` labelled by its title |
| Banner | `status` (error: `alert`) |
| SMS counter | `aria-live="polite"` |
| Stepper | `list` "অবস্থা"; `aria-current="step"` on the current item |
| Voice button | "কণ্ঠবার্তা শুনুন" / "থামান" (`aria-pressed` while playing) |
| Field options | `radiogroup` "কী দেখলেন? — {place}"; each `radio` with its label |
| `/discover/1` waffle (English) | `img`: "100 squares: 56 came back, 44 stayed gone" |
| `/discover/2` maps | `img`: "NadiNet's 20 places: 9 really lost land within 4 weeks" / "The usual guess's 20 places: 0 lost land" |

### 7.6 String inventory (Bangla is a **draft**: proofread every line, C1)

**Global and freshness**
| Key | বাংলা | English |
|---|---|---|
| `app.name` | নদীনেট | NadiNet |
| `nav.back` | পেছনে | Back |
| `nav.skip` | মূল অংশে যান | Skip to main content |
| `sheet.close` | বন্ধ করুন | Close |
| `demo.banner` | ডেমো — পুরনো তথ্য ({date})। কিছুই কাউকে পাঠানো হবে না। | Demo: past data ({date}). Nothing will be sent to anyone. |
| `fresh.pass` | স্যাটেলাইট ছবি: {date} | Satellite pass: {date} |
| `fresh.next` | পরের আপডেট: আনুমানিক {date} | Next update: about {date} |
| `stale.banner` | এই তালিকা {n} দিন পুরনো। নতুন স্যাটেলাইট ছবি এখনো আসেনি; পরের ছবি আনুমানিক {date}। | This list is {n} days old. No new satellite image yet; the next is expected about {date}. |
| `verystale.banner` | সতর্কতা: এই তালিকা {n} দিন পুরনো। নদী এর মধ্যে বদলে থাকতে পারে — শুধু এর ওপর ভরসা করবেন না। | Caution: this list is {n} days old. The river may have changed; don't rely on it alone. |
| `expired.banner` | এই তালিকার মেয়াদ শেষ ({date} পর্যন্ত ছিল)। | This list has expired (it covered up to {date}). |
| `expired.tier` | মেয়াদ শেষ | Expired |
| `offline.banner` | ইন্টারনেট নেই। {date}-এর জমা রাখা তালিকা দেখানো হচ্ছে। | No internet. Showing the saved list from {date}. |
| `loading` | তালিকা আনা হচ্ছে… | Loading the list… |
| `slow` | নেটওয়ার্ক ধীর। একটু অপেক্ষা করুন, বা পরে আবার চেষ্টা করুন। | The network is slow. Wait a little, or try again later. |
| `retry` | আবার চেষ্টা করুন | Try again |
| `error.list` | তালিকা খোলা যায়নি। | The list couldn't be opened. |
| `error.call` | সমস্যা থাকলে ফোন করুন: {phone} | If it keeps happening, call: {phone} |

**`/today` and the sheet**
| Key | বাংলা | English |
|---|---|---|
| `today.h1` | এই দুই সপ্তাহে আগে কোথায় যাবেন | Where to inspect first this fortnight |
| `today.union.label` | ইউনিয়ন বেছে নিন | Choose a union |
| `today.union.option` | {union} ইউনিয়ন, {upazila} | {union} Union, {upazila} |
| `today.list.h2` | আগে যাবেন এই {n}টি জায়গায় | Go to these {n} places first |
| `place.village` | {village}, {bank} | {village}, {bank} |
| `place.km` | {union}, কিমি {km}, {bank} | {union}, km {km}, {bank} |
| `bank.W` / `bank.E` | পশ্চিম তীর / পূর্ব তীর | west bank / east bank |
| `tier.high` / `tier.watch` | সবচেয়ে বেশি ঝুঁকি / নজরে রাখুন | Highest / Watch |
| `today.map.h2` | মানচিত্র | Map |
| `today.map.caption` | আনুমানিক অবস্থান। নম্বর তালিকার সাথে মিলবে। | Approximate positions. The numbers match the list. |
| `today.share` | তালিকা পাঠান / প্রিন্ট করুন | Send or print the list |
| `today.share.pdf` | PDF ব্রিফ খুলুন | Open the PDF brief |
| `today.share.link` | লিংক পাঠান | Send the link |
| `today.share.copied` | লিংক কপি হয়েছে | Link copied |
| `today.share.offline` | লিংক পাঠাতে ইন্টারনেট লাগবে | Sending a link needs internet |
| `today.field` | পরিদর্শনের ফল জানান | Report from the field |
| `today.empty.h` | এবারের তালিকায় {union}-এর কোনো জায়গা নেই। | No place in {union} Union is on this fortnight's list. |
| `today.empty.body` | তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ। তীরে ভাঙন দেখলে পরিদর্শনের ফল জানান। | Not being on the list doesn't mean safe. If you see erosion, report it. |
| `today.empty.link` | পাশের ইউনিয়নের তালিকা → | Neighbouring unions → |
| `footer.notsafe` | তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ। | Not being on the list doesn't mean safe. |
| `footer.skill` | পরীক্ষায় (২০২৩–২৫) তালিকার প্রতি ২০টির মধ্যে গড়ে প্রায় ৮টিতে সত্যিই ভাঙন হয়েছে। | In tests on 2023–25, about 8 of every 20 listed places really lost land. |
| `footer.evidence` | প্রমাণ দেখুন → | See the evidence → |
| `sheet.why` | কেন তালিকায় | Why it's on the list |
| `sheet.draft` | সতর্কবার্তার খসড়া | Draft a warning |
| `sheet.watchnote` | সতর্কবার্তা শুধু 'সবচেয়ে বেশি ঝুঁকি' জায়গার জন্য। | Warnings are only for 'Highest' places. |
| `sheet.history` | গত ১২ মাসে তীর | The bank over the last 12 months |
| `sheet.history.retreat` | ১২ মাসে তীর {n} মিটার পিছিয়েছে | In 12 months the bank retreated {n} m |
| `sheet.history.advance` | ১২ মাসে তীর {n} মিটার এগিয়েছে | In 12 months the bank built out {n} m |
| `sheet.history.none` | তথ্য নেই | No data |

**`/who`**
| Key | বাংলা | English |
|---|---|---|
| `who.title` / `who.h1` | সতর্কবার্তা / সতর্কবার্তার খসড়া | Warning / Draft warning |
| `who.sms.label` | এসএমএস বার্তা (বদলাতে পারেন) | SMS text (you can edit it) |
| `who.sms.count` | {n} অক্ষর · {p}টি এসএমএস অংশ | {n} characters · {p} SMS parts |
| `who.sms.long` | বার্তাটি {p}টি অংশে যাবে — খরচ বাড়বে। ছোট করুন। | This will go as {p} parts and cost more. Shorten it. |
| `who.sms.empty` | বার্তা লিখুন | Write the message |
| `who.voice.play` / `who.voice.stop` | কণ্ঠবার্তা শুনুন / থামান | Listen to the voice message / Stop |
| `who.roles.h2` | কে কী করবেন | Who does what |
| `who.drafter` / `who.drafter.you` | খসড়া করেছেন / আপনি ({role}) | Drafted by / You ({role}) |
| `who.role.change` | পদবী বদলান | Change role |
| `who.approver` | অনুমোদন দেবেন | Must approve |
| `who.recipients` | যাদের কাছে যাবে | Will reach |
| `who.recipients.value` | {union} ইউনিয়নের নিবন্ধিত পরিবার ও স্বেচ্ছাসেবক | Registered households and volunteers in {union} Union |
| `who.recipients.demo` | ডেমো: কোনো ফোন নম্বর নেই | Demo: no phone numbers |
| `who.status.h2` | অবস্থা | Status |
| `who.step.1–4` | খসড়া · অনুমোদনের জন্য পাঠানো · অনুমোদিত · পাঠানো হয়েছে | Draft · Sent for approval · Approved · Sent |
| `who.send` / `who.sending` | অনুমোদনের জন্য পাঠান / পাঠানো হচ্ছে… | Send for approval / Sending… |
| `who.rule` | অনুমোদন ছাড়া কোনো বার্তা কারও কাছে যাবে না। | No message reaches anyone without approval. |
| `who.sent` | পাঠানো হয়েছে। {approver} অনুমোদন দিলে বার্তা যাবে। | Sent. The message goes out once {approver} approves. |
| `who.offline` | ইন্টারনেট নেই। খসড়া ফোনে জমা আছে; ইন্টারনেট এলে আবার চাপুন। | No internet. The draft is saved on this phone; press again when you're online. |
| `who.error` | পাঠানো যায়নি ({code})। খসড়া জমা আছে। আবার চেষ্টা করুন। | Couldn't send ({code}). The draft is saved. Try again. |
| `who.expired` | তালিকার মেয়াদ শেষ — নতুন তালিকা এলে খসড়া করুন। | The list has expired. Draft when a new list arrives. |
| `who.notallowed` | এই জায়গার জন্য সতর্কবার্তা খসড়া করা যায় না — এটি 'সবচেয়ে বেশি ঝুঁকি' তালিকায় নেই। | A warning can't be drafted here: it isn't a 'Highest' place. |
| `who.restored` | আগের খসড়া ফিরিয়ে আনা হয়েছে | Your earlier draft was restored |
| `who.back` | তালিকায় ফিরুন | Back to the list |
| `who.approve` / `who.return` / `who.reason` | অনুমোদন করুন / ফেরত পাঠান / কারণ লিখুন | Approve / Send back / Write a reason |
| `who.age` | তালিকার বয়স: {n} দিন | Age of the list: {n} days |
| `who.notice` | কমিউনিটি নোটিশ (PDF) | Community notice (PDF) |
| `who.demo.approved` | ডেমো: আসলে কিছু পাঠানো হয়নি। | Demo: nothing was actually sent. |
| `role.h` | আপনার পদবী | Your role |
| `role.options` | পিআইও · ইউএনও · বাপাউবো প্রকৌশলী · এনজিও কর্মকর্তা · ইউপি চেয়ারম্যান বা সদস্য · অন্য | PIO · UNO · BWDB engineer · NGO officer · UP chair or member · Other |

**`/field-check`**
| Key | বাংলা | English |
|---|---|---|
| `field.title` / `field.h1` | মাঠের খবর / মাঠের খবর — {union} | Field report / Field report: {union} |
| `field.intro` | প্রতিটি জায়গা দেখে একটি উত্তর বেছে নিন। ইন্টারনেট না থাকলেও খবর ফোনে জমা থাকবে। | Visit each place and pick one answer. Reports stay on the phone even without internet. |
| `field.unsent` | {n}টি খবর ফোনে জমা, পাঠানো বাকি | {n} reports saved on this phone, not yet sent |
| `field.sendnow` | এখন পাঠান | Send now |
| `field.q` | কী দেখলেন? | What did you see? |
| `field.eroding` / `field.stable` / `field.notreached` | ভাঙছে / স্থির / যেতে পারিনি | Eroding / Stable / Couldn't reach |
| `field.note` | মন্তব্য (ইচ্ছা হলে) | Note (optional) |
| `field.submit` / `field.saving` | জমা দিন / জমা হচ্ছে… | Save / Saving… |
| `field.saved` | ফোনে জমা হয়েছে। ইন্টারনেট এলে পাঠানো হবে। | Saved on this phone. It will be sent when you're online. |
| `field.status.none` | এখনো খবর নেই | No report yet |
| `field.status.saved` | {answer} · ফোনে জমা | {answer} · saved on phone |
| `field.status.sent` | {answer} · পাঠানো হয়েছে ✓ | {answer} · sent ✓ |
| `field.pick` | একটি উত্তর বেছে নিন | Pick one answer |
| `field.storage` | ফোনে জমা করা যায়নি — ফোনে জায়গা খালি করুন বা পরে চেষ্টা করুন। | Couldn't save on this phone. Free up space or try later. |
| `field.offline` | ইন্টারনেট নেই — পরে পাঠানো হবে। | No internet. It will be sent later. |
| `field.empty` | এবারের তালিকায় কোনো জায়গা নেই। তবু ভাঙন দেখলে ইউনিয়ন পরিষদকে জানান। | No places are listed this fortnight. If you still see erosion, tell the union parishad. |
| `field.csv` | CSV ডাউনলোড করুন | Download CSV |

**Paper**
| Key | বাংলা |
|---|---|
| `brief.title` | নদীনেট — {union} ইউনিয়ন, {upazila} |
| `brief.instruction` | এই দুই সপ্তাহে আগে এই জায়গাগুলো পরিদর্শন করুন |
| `brief.col` | # · জায়গা ও কারণ · পরিদর্শনের ফল |
| `brief.report` | পরিদর্শনের ফল {date}-এর মধ্যে জানান |
| `brief.report2` | QR স্ক্যান করুন, বা ফোন করুন: {phone} |
| `brief.qr1` / `brief.qr2` | মাঠের খবর / অনলাইন তালিকা |
| `brief.approval` | জনসাধারণের কাছে সতর্কবার্তা যায় শুধু অনুমোদিত কর্মকর্তার মাধ্যমে। |
| `brief.paper` | ইন্টারনেট না থাকলে এই কাগজই তালিকা। |
| `brief.old` | এই তালিকা {n} দিন পুরনো |
| `notice.h1` | {village}-এর নদীতীরে ভাঙনের ঝুঁকি বেশি |
| `notice.a1` / `a2` / `a3` | মালামাল ও গবাদিপশু সরানোর প্রস্তুতি নিন / তীরের কিনারা থেকে দূরে থাকুন / ইউনিয়ন পরিষদের নির্দেশনা মেনে চলুন |
| `notice.mark` | এই অংশ |
| `notice.approved` | অনুমোদন: {role}, {upazila} · {date} |
| `notice.listen` / `notice.call` / `notice.report` | শুনতে স্ক্যান করুন / অথবা ফোন করুন: {phone} / ভাঙন দেখলে জানান: {phone} |
| `notice.caution` | অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন। |
| `notice.demo` | উদাহরণ — পুরনো তথ্য ({date}), আসল সতর্কবার্তা নয় |

**Numbers and dates.** Digits ০ ১ ২ ৩ ৪ ৫ ৬ ৭ ৮ ৯. Months: জানুয়ারি, ফেব্রুয়ারি, মার্চ, এপ্রিল, মে, জুন, জুলাই, আগস্ট, সেপ্টেম্বর, অক্টোবর, নভেম্বর, ডিসেম্বর.

**Model reasons** (the 19 templates in `src/explain/shap_reasons.py:48–87`; needs H1)
| Key | English (current) | বাংলা (draft) |
|---|---|---|
| `r.ret28` | Bank retreated {m} in the last 4 weeks | গত ৪ সপ্তাহে তীর {m} মিটার সরেছে |
| `r.ret84` | Bank retreated {m} in the last 12 weeks | গত ১২ সপ্তাহে তীর {m} মিটার সরেছে |
| `r.rawlast` | latest pass shows a further {m} (unconfirmed) | সর্বশেষ ছবিতে আরও {m} মিটার (এখনো নিশ্চিত নয়) |
| `r.pattern` | Little recent retreat, but the recent pattern still raises risk | সম্প্রতি তীর কম সরেছে, তবে সাম্প্রতিক ধরন ঝুঁকি বাড়াচ্ছে |
| `r.year` | Lost {m} of bank over the past year | গত এক বছরে {m} মিটার তীর ভেঙেছে |
| `r.year.generic` | Past-year history raises risk | গত এক বছরের ভাঙন ঝুঁকি বাড়াচ্ছে |
| `r.channel` | Main flowing channel is {m} from the bank | মূল স্রোত তীর থেকে {m} মিটার দূরে |
| `r.channel.closer` | …and moved {m} closer | …এবং {m} মিটার কাছে এসেছে |
| `r.channel.generic` | Main channel position | মূল স্রোতের অবস্থান |
| `r.nochar` | No char shields this bank from the flow | তীরের সামনে স্রোত আটকানোর মতো কোনো চর নেই |
| `r.littlechar` | Little char protection in front of the bank | তীরের সামনে চরের আড়াল কম |
| `r.width` | A {m}-wide channel runs along the bank | তীর ঘেঁষে {m} মিটার চওড়া একটি ধারা বইছে |
| `r.deep` | Deep water close to the bank | তীরের কাছে গভীর পানি |
| `r.bend` | Bank sits on an outer bend / in a recess | তীরটি নদীর বাঁকের বাইরের দিকে |
| `r.rising` | River is rising (more open water than 12 days ago) | নদীর পানি বাড়ছে (১২ দিন আগের চেয়ে বেশি পানি) |
| `r.falling` | River is falling after high water | বড় পানির পর নদীর পানি নামছে |
| `r.stage` | River stage is typical of high-erosion periods | পানির উচ্চতা ভাঙনের সময়ের মতো |
| `r.monsoon` | Monsoon season | বর্ষাকাল |
| `r.neigh` / `r.neigh.generic` | Neighbouring segments retreated {m} on average in 12 weeks / Nearby segments are active | পাশের জায়গাগুলোতে ১২ সপ্তাহে গড়ে {m} মিটার তীর সরেছে / আশপাশেও ভাঙন চলছে |
| `r.height` | Bank height about {h} m above the river (DEM) | তীর নদী থেকে প্রায় {h} মিটার উঁচু |

### 7.7 Code changes the design depends on (not design work; scoped here so nothing is guessed)
| # | Change | Where | Needed by |
|---|---|---|---|
| H1 | Emit reasons as `{key, values}` as well as English | `src/explain/shap_reasons.py` | `/today` (any Bangla reason) |
| H2 | A gazetteer with union, upazila, km and village range per stretch, plus a `checked` flag | U1 / U1b output | `/today`, brief, notice |
| H3 | `POST /api/field-reports` (append-only; CSV export) | `src/api/main.py` | Live sync for `/field-check` (CSV-only before) |
| H4 | `scripts/build_field_pages.py`: static field pages + brief and notice PDFs via headless Chromium | new | U2, U4, U7 |
| H5 | A per-union contact table (roles; numbers only with consent) | new data file | `/who` |
| H6 | `sw.js`: cache the field pages and union JSON, stale-while-revalidate | new | offline |
| H7 | `src/claims.py` entries for 26,099 / 14,711 / 56.4% / 61.1% / 53.8% / 9 of 20 / 64 of 65 | `src/claims.py` | `/discover`, `/evidence` |
| H8 | A Next.js rewrite from `/today/:u` to `/f/today-:u.html` (and the same for `/who` and `/field-check`) | `app/next.config.*` | Routing |

---

## Part 8 — Changes this spec makes to FINAL_PLAN.md (applied in the same commit)
1. **5.2 rule 6:** the freshness thresholds become the four states in 1.8 (stale > 14, very stale > 24, expired > 28 days).
2. **5.4 Screen A:** on the phone, **the list comes before the map** (principle 1).
3. **5.5 Output 2:** the community notice is **A4 only**, and its "not on the list" line is replaced by **"অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন।"**
4. **5.6 U4:** the test becomes P1 (≤ 3 s on the 3G profile, ≤ 5 s on slow 3G) plus P2 (≤ 36 KB). The field pages are **static HTML**, not Next.js routes. U4 is 3 days (the prototype is its first half-day).
5. **Part 11, 16–20 Dec:** the prototype is built 16–17 Dec, and **Round P (3 users) runs 19–20 Dec**, before U4 code on 21 Dec.

---

**Closing, as asked, with the false parts corrected:**

Every screen is specified. Every state is defined. Every interaction is documented. Every accessibility requirement is
**specified**, and will count as **met** only when checks A1–A8 in Part 5 pass on the built pages. The prototype has
**not yet** been tested with 3 users: that test is scheduled for **19–20 Dec 2026** (Part 6), with its decision rules fixed in advance.
**The design is ready for the prototype, not yet for build.** It becomes ready for build when Part 6's results are logged here as v1.1.
