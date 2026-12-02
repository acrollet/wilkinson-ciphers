# LOC 3044 (from line 20) and LOC 3045: the excerpt with surviving plaintext

The contemporary plaintext of this stretch is in `vendor/wilkinson/data/eval/plaintext.txt` ("I found him the man you
described … as if they had acted without any other [view]"); it is the source of 100 of the 169 clean anchors and is not re-read
here. What the reconstructed key adds is a check of the pairs that conflict with each other, and readings for the
tokens the plaintext leaves as "?". Marks as in `decode_3044.md`. Per-token predictions with each token's own pair
withheld: `eval_withheld.tsv`.

## Withheld-pair test (the model never sees the token's own code-word pair, nor any repetition of that code)

145 dictionary tokens in the excerpt. 7 have an unreadable plaintext word; 14 belong to pairs set aside beforehand as
contradictory (listed below); of the remaining 124:

| result | tokens |
|---|---|
| predicted headword is exactly the plaintext word's entry | 26 (21%) |
| off by 1 entry | 20 |
| off by 2 entries | 15 |
| off by 3-5 entries | 24 |
| off by more than 5 entries | 39 (31%) |

So 61 of 124 (49%) fall within two entries and 85 (69%) within five. A reader with the key's ±5 window and the sentence
in front of them recovers most of these; the key alone names the right entry one time in five.

## Pairs set aside, and what the key says about them

| code | plaintext | finding |
|---|---|---|
| `182.[9]=` | depend | misread `189.[9]=` (depend, LOC 2916; dependence is `189.[14]=`, five entries on, as in the key) |
| `555.[12]-` | reasons | misread `555.[19]-` (reason, twice in the same letter) |
| `91.[26]=` | can | column slip for `91.[26]-` (four times) |
| `294.[20]=` | garrison | the code is "friend": "for fear of missing your friend there" |
| `62.[30]-`, `62.[17]- +ing` | before, beginning | cannot both stand (BEFORE precedes BEGIN). With `62.[17]=` (column 2) the key gives To BEGIN exactly, and BEFORE 3-4 entries before the predicted entry of `62.[30]-`: a column-mark slip in "beginning" |
| `371.[20]-`, `371.[21]-` | indeed, independence | cannot be consecutive entries. `371.[21]=` (column 2) puts INDEPENDENCE 6 entries before the prediction; the unsolved transcript reads `391.[21]-`, which the key excludes (INTRIGUE …) |
| `119.[14]-` | dignity | page 119 is CI-/CL-. `199.[14]-` gives DIGNITY at +3: 1/9 misread |
| `595.[18]-` | see | out of order (after "second" 598). `599.[18]=` is SEE in the key, the code read "seeing" on LOC 3047 |
| `161.[20]=`, `162.[1]-` | countries, countries | the key has COUNTRY, COUNTRY, COUNTRYMAN, COUNTY at 161 col. 2 entries 17-20 (±3); both codes are within 4 entries of COUNTRY. Not resolved |
| `626.[11]-`, `629.[16]-` | sorry, sorry | SORRY is 3 entries before the prediction for `629.[16]-`; `626.[11]-` falls at SOD-/SOFT-. The first "sorry" ("I am … for the fates of O.") is another S-word; unread |
| `585.[14]=` | gave | the key gives SACRIST-/SAD-; "gave" cannot be on p. 585. Unread |

## Tokens the plaintext marks "?"

| code | context | key (distance from prediction) |
|---|---|---|
| `654.[2]-` | "the same reason and the same interest ‹still?› ? , and indeed I cannot well see how they can alter" | subsist? (-5) |
| `63.[16]=` | "I depend too much on the justice and prudence of Washington to ? that ever it will be carried into execution" | believe? (+4); also the 2020 guess |
| `394.[19]-` | "I look upon that measure as a land ? speculated by many characters" | job? (-4) / jobber? (-2) |
| `522.[2]=` | "speculated by many characters on ? not only in that state" (also LOC 3047 l. 24) | unread (PRECEDENCE … in the key) |
| `436.[15]=` | "the insurrection at Fort C. was a mad ? " | measure (To MEASURE; measure° is `436.[14]=`) |
| `543.[8]= +ing` | "as to employ millions in ?ing those rights" | purchas[ing]?? (about +12) |
| `[1142]^ 251.[3]-` | "who will accomplish their mercenary ? ? when it should never be carried into execution" | views (table word, Miró bank) even° |

## Plaintext words the key contradicts (own pair withheld)

| code | plaintext | key prediction | comment |
|---|---|---|---|
| `520.[9]-` | praise ("the king of Spain might praise those lands in the same manner as any citizen") | POSSIBLE; PRAISE is 129 entries later | read **possess?** (To POSSESS is 7 entries before the predicted entry). The modern transcript of the old plaintext probably misreads "possess" |
| `648.[19]-` | stringent ("supported by the stringent political reasons") | STREAMER; STRINGENT is 40 entries later | not confirmed. STRENUOUS is 6 entries after the prediction; "strongest" is what one expects, and the 2020 bank puts "strong(ly)" at 649.[14]= (their guess), 60 entries after STRINGENT |

Both words are in `anchors.tsv` as clean anchors (they pass every dictionary-independent test) and were used as such in
the validation; they count there as two of Sheridan's misses. The key builder drops their columns as inconsistent
with their neighbours.
