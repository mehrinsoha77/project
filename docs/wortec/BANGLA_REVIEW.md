# Bangla terms: what each must mean, and how it could be misread

For the native-speaker review (3 days, FINAL_PLAN Module 4). Every string in `app/i18n/bn.json` is still **DRAFT**:
it was written by Claude, not by a native speaker. This sheet lists the terms most likely to be read the wrong way,
what they must mean, and what was changed on 13 Dec 2026 to make the wrong reading less likely.
**The reviewer decides.** If a better word exists in the Sirajganj/Tangail variety, use it and note it here.

How to test a term: show it to someone from the reach **without explaining it**, ask "what does this tell you to do?",
and write down their words. A term passes when they say what the "Must mean" column says.

## Changed on 13 Dec 2026

| Where | Was | Now | Must mean | Why it was changed |
|---|---|---|---|---|
| `/today` headline, brief instruction | এই **পক্ষে** আগে কোথায় যাবেন | এই **দুই সপ্তাহে** আগে কোথায় যাবেন | "Where to go first in these two weeks" | পক্ষে is most often read as "in favour of / on the side of", not "fortnight" |
| Empty list (screen, brief, field page) | এই পক্ষে … তালিকায় নেই | **এবারের তালিকায়** … নেই | "This list has no place in this union" | Same as above |
| Not-safe line (every screen and the brief) | তালিকায় না থাকার মানে নিরাপদ নয় | তালিকায় না থাকার মানে **এই নয় যে জায়গাটি নিরাপদ** | "Not being on the list doesn't mean it is safe" | The short form can be read as "not being on the list means *not safe*" |
| Date line | স্যাটেলাইট **পাস**: {date} | স্যাটেলাইট **ছবি**: {date} | "Date of the satellite image" | পাস reads as "passed (an exam)" or "a permit" |
| Reasons: retreat | তীর {m} মিটার **সরেছে** | তীর {m} মিটার **পিছিয়েছে** | "The bank moved back (towards the land) by m" | সরেছে ("moved") gives no direction; it could mean the bank grew |
| Reason: past year | {m} মিটার তীর **ভেঙেছে** | তীর {m} মিটার **পিছিয়েছে** | Same | ভেঙেছে states the land is lost for good; the radar can't say that yet (56% of such retreats come back) |
| Reason: latest image | সর্বশেষ ছবিতে আরও {m} মিটার | সর্বশেষ ছবিতে তীর আরও {m} মিটার পিছিয়েছে বলে মনে হচ্ছে (এখনো নিশ্চিত নয়) | "The newest image suggests another m, not yet confirmed" | The old line had no verb |
| Reason: river stage | পানির উচ্চতা ভাঙনের সময়ের মতো | এমন পানির উচ্চতায় সাধারণত ভাঙন বেশি হয় | "At this water level, erosion is usually higher" | The old line was unclear |
| Reason: falling river | বড় পানির পর নদীর পানি নামছে | নদীর পানি অনেক বাড়ার পর এখন নামছে | "The river is going down after high water" | বড় পানি is regional; kept the plain form |
| Reason: bank height | তীর নদী থেকে প্রায় −০.৭ মিটার উঁচু | তীর নদীর পানির প্রায় সমান উঁচু (for heights under 1 m) | "The bank is about level with the water" | A negative height is meaningless, and it's too close to the false claim that the land is below the river |
| Place label (village not checked) | গোহালিয়াবাড়ী, কিমি ৬১.৩, পূর্ব তীর | গোহালিয়াবাড়ী, পূর্ব তীর, ৬১.৩ কিমি + a key line | "East bank of Gohaliabari, at the 61.3 km mark" | "km 61.3" with no reference reads as "61 km away". The key says where km is counted from |
| Field answer | স্থির | ভাঙন নেই | "No erosion seen" | স্থির can also mean "decided/fixed" |
| Field button, page titles | মাঠের খবর (দিন) | পরিদর্শনের ফল (জানান) | "Report the result of the visit" | মাঠ can be read as a crop field or a playground |
| Download buttons | CSV নামান | CSV ডাউনলোড করুন | "Download the CSV" | নামান also means "take down / lower" |

## Kept, but check these with a reader

| Term | Must mean | Possible misreading | What to ask the reader |
|---|---|---|---|
| সবচেয়ে বেশি ঝুঁকি (tier) | "Highest on this list; an official may draft a warning" | "Danger now, leave at once" | "If you see this next to a place, what would you do?" |
| নজরে রাখুন (tier) | "On the list; check it, but no warning yet" | "Nothing to do" | Same question |
| বর্ষাকাল (reason, sometimes alone) | "It's the monsoon, which raises the risk" | "It's only because of the rain" | "Why is this place on the list?" |
| ভাঙছে / ভাঙন নেই / যেতে পারিনি | Eroding / no erosion seen / couldn't get there | — | Can a field worker tick one in 5 s? |
| কিমি key line | Distance south along the bank from NadiNet's northern limit near Sariakandi | That the distance is from the reader's village | Can they find place 1 on the map using it? |
| বাপাউবো প্রকৌশলী | BWDB engineer | — | Is বাপাউবো the abbreviation people use locally? |
| ৪ (the digit four) in map circles | 4 | Latin 8 (they look alike in small type) | Native readers usually read ৪ correctly; check the 14 pt map discs |
| Union and upazila names (`data/processed/admin_names_bn.json`) | The official Bangla spelling | Wrong spelling on paper | Check every name against the union parishad's own sign or seal |

## Not changed by design

- **No percentages and no "probability" on any Bangla screen or paper.** Officials see a place and a reason, never a model number.
- **No village name until it's VERIFIED** (U1b). Until then, the union name and the km mark are shown.
- **The community notice never shows a list.** Its last line is অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন.
