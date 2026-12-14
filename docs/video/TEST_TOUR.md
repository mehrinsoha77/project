# NadiNet full feature test: desktop video

Video: [`nadinet_full_test_tour.mp4`](nadinet_full_test_tour.mp4) (12:58, 1920×1080, captions, no audio). Recorded 2026-12-14 against a local production build (`npm run build && npx next start`), demo data from 2023.
Script: [`source/test_tour.cjs`](source/test_tour.cjs). Each check below runs on the real result (downloaded file contents, PDF page count and size, clipboard text, redirect target, saved state) and is shown on screen as a green or red box.

**Result: 62 of 62 checks passed.**

## Chapters

| Time | Chapter |
|---|---|
| 0:22 | 1. Home page |
| 1:10 | 2. Choose a union |
| 1:27 | 3. Where to go first |
| 2:25 | 4. Other unions |
| 3:01 | 5. Download, share, offline |
| 3:43 | 6. Short links |
| 4:01 | 7. Report what you saw |
| 4:55 | 8. Hand in, then clear |
| 5:24 | 9. Union brief, every upazila |
| 7:22 | 10. Villages are never guessed |
| 7:42 | 11. The whole river |
| 8:58 | 12. Draft → approve → send |
| 10:38 | 13. Weekly brief and notice |
| 11:13 | 14. Replay, booth, evidence |
| 12:28 | 15. Automatic checks |

## Checks

| Time | Check | Result | Detail |
|---|---|---|---|
| 0:39 | Dark theme | PASS | html has class "dark": yes; saved setting: nadinet.theme = dark |
| 0:46 | Light theme back | PASS | html class "dark" removed |
| 0:58 | Cloud/radar slider | PASS | slider moved left and right; value now 50 |
| 1:16 | All unions listed | PASS | 51 unions in 14 upazilas, each a link to its own page |
| 1:35 | Ranked list | PASS | 4 places, ranked 1…4; levels: নজরে রাখুন, নজরে রাখুন, নজরে রাখুন, নজরে রাখুন |
| 1:53 | Place details open | PASS | opened: গোহালিয়াবাড়ী, পূর্ব তীর, ৬০.৫ কিমি × নজরে রাখুন কেন তালিকায় গত ৪ সপ্তাহে তীর ৩০ মিটার পিছিয়েছে; সর্বশেষ ছবিতে তীর আর… |
| 2:07 | Details close (Esc key) | PASS | the panel closed; focus returned to the list |
| 2:15 | English page | PASS | page language: en · Where to inspect first this fortnight |
| 2:22 | Back to Bangla | PASS | page language: bn · এই দুই সপ্তাহে আগে কোথায় যাবেন |
| 2:30 | Union switch | PASS | address now: /today/katuli/2023-08-29; heading: এই দুই সপ্তাহে আগে কোথায় যাবেন; places: 1 |
| 2:45 | Several unions together | PASS | address: /today?u=kakua,katuli&d=2023-08-29; shows places from Katuli and Kakua in one list |
| 2:56 | Empty union | PASS | shows: “এবারের তালিকায় ভারড়া-এর কোনো জায়গা নেই।”; and: not being on the list doesn't mean it is safe;; if you see erosion, tell the union parishad. |
| 3:06 | CSV download | PASS | file: nadinet-gohaliabari-2023-07-24.csv (3374 bytes); 6 rows; header: rank,stretch_id,place,tier,top_reason,reason_en,lat_lon,pass_date; row 1: 1,E-61300,"গ… |
| 3:16 | Copy link | PASS | clipboard: http://localhost:3125/today?u=gohaliabari&d=2023-07-24 |
| 3:23 | Link opens the same list | PASS | the copied address opens Gohaliabari, 24 Jul 2023 |
| 3:27 | Desktop layout | PASS | on a desktop the send/CSV buttons sit on the page;; the “send or print” pop-up is only used on phones |
| 3:37 | Offline | PASS | offline banner shown: ইন্টারনেট নেই। ২৪ জুলাই ২০২৩-এর জমা রাখা তালিকা দেখানো হচ্ছে।; send link refused: লিংক পাঠাতে ইন্টারনেট লাগবে |
| 3:47 | /t/43 → Today | PASS | typed: /t/43; landed: /today/gohaliabari |
| 3:54 | /f/43 → Field check | PASS | typed: /f/43; landed: /field-check/gohaliabari |
| 3:58 | All QR short links | PASS | 51 of 51 union codes redirect to the right union |
| 4:32 | Three answers saved | PASS | place 1: ভাঙছে · ফোনে জমা; place 2: ভাঙন নেই · ফোনে জমা; place 3: যেতে পারিনি · ফোনে জমা; place 4: এখনো খবর নেই |
| 4:41 | Kept after reload | PASS | 3 reports still saved on this device |
| 4:51 | Answer required | PASS | message: “একটি উত্তর বেছে নিন” (pick one answer) |
| 5:03 | Field CSV | PASS | file: nadinet-field-reports-2026-12-14.csv; 3 reports; id,stretch_id,union,pass_date,place,answer,note,saved_at,device,; 76c927bc-a926-4d31-a24d-f90d1f2a338d… |
| 5:14 | Delete with confirmation | PASS | asked: “CSV ডাউনলোড করা হয়েছে তো? সব খবর এই ফোন থেকে মুছে যাবে।”; reports left: 0 |
| 5:22 | Field check in English | PASS | heading: Field report: Gohaliabari |
| 5:57 | Brief PDF Belkuchi (Belkuchi Paurashava) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 62 KB, 0 places |
| 6:01 | Brief PDF Bhuapur (Arjuna) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 54 KB, 0 places |
| 6:05 | Brief PDF Chauhali (Sadia Chandpur) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 62 KB, 0 places |
| 6:09 | Brief PDF Delduar (Deoli) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 53 KB, 0 places |
| 6:13 | Brief PDF Dhunat (Bhandarbari) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 62 KB, 0 places |
| 6:17 | Brief PDF Gopalpur (Hemnagar) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 53 KB, 0 places |
| 6:21 | Brief PDF Kalihati (Gohaliabari) | PASS | 2 pages, 594.96 x 841.92 pts (A4), 71 KB, 5 places |
| 6:25 | Brief PDF Kazipur (Char Girish) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 56 KB, 1 places |
| 6:29 | Brief PDF Nagarpur (Bhara) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 53 KB, 0 places |
| 6:33 | Brief PDF Sariakandi (Bohail) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 54 KB, 0 places |
| 6:37 | Brief PDF Sarishabari (Aona) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 53 KB, 0 places |
| 6:41 | Brief PDF Shahjadpur (Jalalpur) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 68 KB, 1 places |
| 6:45 | Brief PDF Sirajganj Sadar (Saidabad) | PASS | 1 pages, 594.96 x 841.92 pts (A4), 68 KB, 1 places |
| 6:49 | Brief PDF Tangail Sadar (Katuli) | PASS | 2 pages, 594.96 x 841.92 pts (A4), 70 KB, 5 places |
| 6:54 | Briefs for all 14 upazilas | PASS | ✓ Belkuchi        Belkuchi Paurashava  0 pl · 1p A4 · 62 KB; ✓ Bhuapur         Arjuna               0 pl · 1p A4 · 54 KB; ✓ Chauhali        Sadia Chandpur   … |
| 7:06 | Katuli PDF | PASS | 2 pages · 594.96 x 841.92 pts (A4); Bangla text ≥ 14 pt, inside 15 mm margins (print gate) |
| 7:12 | Every union has a brief | PASS | 51 of 51 union briefs open |
| 7:18 | Brief for an empty union | PASS | Bhara: “no place in this union is on this list. Not being on the list doesn't mean it is safe.” |
| 7:35 | No guessed village names | PASS | 871 stretches mapped to a union and km; villages verified so far: 0; so every place prints as union + bank + km, with this key |
| 8:00 | Map zoom | PASS | zoom in ×2 then out ×1: the map scale changed each time |
| 8:10 | Step through passes | PASS | start: Pass 45 of 104 · 24 Jul 2023; next:  Pass 46 of 104 · 5 Aug 2023; back:  Pass 45 of 104 · 24 Jul 2023 |
| 8:27 | Play / pause | PASS | played: Pass 45 of 104 · 24 Jul 2023 → Pass 53 of 104 · 9 Nov 2023; paused: still Pass 53 of 104 · 9 Nov 2023 |
| 8:39 | Top 20 → place card | PASS | place #3 selected: its card with bank history and reasons opened |
| 8:45 | Top 20 CSV | PASS | file: nadinet-top20-2023-07-24.csv; 20 rows; header: rank,stretch_id,union,upazila,km,tier,top_reason,pass_date; 1,E-61300,Gohaliabari,Kalihati,61.3,Watch,Ba… |
| 8:54 | Dashboard link | PASS | clipboard: http://localhost:3125/dashboard?d=2023-07-24&seg=E-61500 |
| 9:08 | Highest places on this pass | PASS | 2 place(s) can be warned about on 24 Jul 2023:; #2 East bank, km 61.1 Gohaliabari · Highest · +40 m; #4 West bank, km 46.9 Sirajganj Paurashava · Highest · +… |
| 9:18 | Approver named | PASS | ticked: Gohaliabari, east bank, km 61.1; place name filled in: Gohaliabari; must approve: UNO, Kalihati |
| 9:38 | Cannot draft without a place name | PASS | name box empty → Draft button is off |
| 9:50 | Draft made | PASS | SMS (Bangla): নদীভাঙন সতর্কবার্তা: আগামী কয়েক সপ্তাহে গোহালিয়াবাড়ী এলাকার নদীতীরে ভাঙনের ঝুঁকি বেশি। মালামাল ও গবাদিপশু নিরাপদ স্থানে সরানোর প্রস্তুতি নিন… |
| 9:58 | Cannot approve without a name | PASS | Approve stays off until the official’s name and role are typed |
| 10:13 | Approved and logged | PASS | Approved (offline demo). Logged in this browser; nothing was sent.; (offline demo: logged in this browser; no SMS really sent) |
| 10:35 | Discard draft | PASS | draft thrown away; nothing approved or sent |
| 10:42 | Weekly PDF brief | PASS | file: /data/briefs/2023-07-24.pdf; real PDF (starts %PDF) · 1 page · 595.276 x 841.89 pts (A4) |
| 11:07 | Community notice PDF | PASS | 1 A4 page · QR opens /t/43 (Today list); notice says: গোহালিয়াবাড়ী ইউনিয়নের নদীতীরে ভাঙনের ঝুঁকি বেশি / এই অংশ |
| 11:37 | Replay reveal | PASS | frozen on 12 Jul 2023; outcome at the pass ~4 weeks later:; 5 Aug 2023: model top 20 caught 9, persistence top 20 caught 0,; of 26 segments that lost ≥ 40 m.… |
| 12:10 | Booth screens (keys →) | PASS | screen 1: cloud vs radar → the 56% finding; screen 2: replay → all 65 test days |

## Not covered by this video

- Real phones, real printers and real users: the video is desktop Chromium only, and PDFs are checked as files, not on paper.
- Sending a real SMS: the site runs in offline demo mode, so approval is logged in the browser and nothing is sent.
- The base street map (OpenStreetMap tiles) is not shown, as the recording machine had no access to it; the radar image is local.
- Village names: none are verified yet, so every place shows union + bank + km.
