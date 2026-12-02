# D2 leave-one-out validation: Sheridan vs. control dictionaries

Anchors: 169 clean (page, column, entry, word) observations (`anchors.tsv`, class = clean). For each anchor the column start is predicted from all other anchors (every observation of the same code is withheld) and the error is (index of the anchor word in the candidate sequence) - (predicted index), in headword entries. A word with several headword entries (noun/verb homographs) is scored against the nearest of them. Distance = columns to the nearest other anchored column.

The mass parameter (how text length converts to column space) was tuned per dictionary on the same anchors (one parameter; the same grid for every dictionary).

## Sequence quality

| dictionary | source | entries in sequence | anchors located | located by exact form / stem / fuzzy |
|---|---|---|---|---|
| `sheridan_e1780_m3` Sheridan, word list of the 1780 General Dictionary (2 scans; entries confirmed by >=3 of 8 Sheridan scans) | multi-scan | 37845 | 169/169 | 153 / 15 / 1 |
| `sheridan_m3` Sheridan, union of 1780/1789/1790/1797 (>=3 of 8 scans) | multi-scan | 38762 | 169/169 | 153 / 15 / 1 |
| `sheridan_e1789_m3` Sheridan, word list of the London 1789 2nd ed. | multi-scan | 38636 | 169/169 | 153 / 15 / 1 |
| `sheridan_e1790_m3` Sheridan, word list of the London 1790 3rd ed. | multi-scan | 37314 | 167/169 | 149 / 15 / 3 |
| `sheridan_e1797` Sheridan, word list of the London 1797 ed. | multi-scan | 38333 | 165/169 | 149 / 15 / 1 |
| `sheridan_single1780` Sheridan 1780, ONE scan only (generaldictionar00sher), same pipeline as single-scan controls | single scan | 36219 | 163/169 | 145 / 15 / 3 |
| `sheridan_single1789` Sheridan 1789, ONE scan only (11925164bsb) | single scan | 35018 | 154/169 | 137 / 14 / 3 |
| `johnson8vo` Johnson, octavo abridgement (1756 + 1768 + two vol.-2 scans merged) | multi-scan (2 full + 2 half) | 32866 | 144/169 | 125 / 16 / 3 |
| `johnson_single1756` Johnson, octavo abridgement 1756, ONE scan | single scan | 32471 | 137/169 | 118 / 12 / 7 |
| `walker1791` Walker, Critical Pronouncing Dictionary 1791 (one Google scan) | single scan | 35495 | 162/169 | 143 / 15 / 4 |
| `entick1784` Entick/Crakelt 1784 (the verified D1 key: true page/column order, OCR headwords) | page-image key | 32215 | 107/169 | 76 / 8 / 23 |
| `perry1788` Perry, Royal Standard English Dictionary 1788 (BSB scan; OCR recovers ~40% of entries) | single scan, poor | 11387 | 45/169 | 31 / 2 / 12 |
| `jones1798` Jones, Sheridan Improved 1798 (ECCO microfilm OCR; ~60% of entries) | single scan, poor | 23124 | 125/169 | 102 / 16 / 7 |
| `kenrick1773` Kenrick 1773 (ECCO microfilm OCR; ~30% of entries) | single scan, very poor | 13111 | 82/169 | 67 / 8 / 7 |

## Distance class: same col

| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |
|---|---|---|---|---|---|---|
| `sheridan_e1780_m3` | 31 | 17 (55%) | 23 (74%) | 28 (90%) | 29 (94%) | 0 |
| `sheridan_m3` | 31 | 15 (48%) | 23 (74%) | 28 (90%) | 29 (94%) | 1 |
| `sheridan_e1789_m3` | 31 | 15 (48%) | 23 (74%) | 28 (90%) | 29 (94%) | 1 |
| `sheridan_e1790_m3` | 31 | 13 (42%) | 23 (74%) | 26 (84%) | 29 (94%) | 1 |
| `sheridan_e1797` | 30 | 12 (40%) | 19 (63%) | 26 (87%) | 28 (93%) | 1.0 |
| `sheridan_single1780` | 31 | 18 (58%) | 24 (77%) | 27 (87%) | 29 (94%) | 0 |
| `sheridan_single1789` | 27 | 13 (48%) | 22 (81%) | 22 (81%) | 25 (93%) | 1 |
| `johnson8vo` | 24 | 8 (33%) | 19 (79%) | 21 (88%) | 22 (92%) | 1.0 |
| `johnson_single1756` | 19 | 9 (47%) | 10 (53%) | 10 (53%) | 17 (89%) | 1 |
| `walker1791` | 29 | 15 (52%) | 21 (72%) | 23 (79%) | 25 (86%) | 0 |
| `entick1784` | 10 | 0 (0%) | 6 (60%) | 6 (60%) | 10 (100%) | 1.0 |
| `perry1788` | 6 | 2 (33%) | 4 (67%) | 4 (67%) | 4 (67%) | 1.0 |
| `jones1798` | 18 | 5 (28%) | 13 (72%) | 14 (78%) | 16 (89%) | 1.0 |
| `kenrick1773` | 2 | 0 (0%) | 0 (0%) | 0 (0%) | 2 (100%) | 4.0 |
| *Sheridan e1780_m3 with a random 10% of entries deleted (mean of 6 draws)* | 27 | 11.3 (42%) | 19.0 (70%) | 21.7 (80%) | 25.0 (93%) | |
| *Sheridan e1780_m3 with a random 15% of entries deleted (mean of 6 draws)* | 25 | 9.0 (36%) | 17.0 (69%) | 19.5 (79%) | 22.3 (91%) | |
| *Sheridan e1780_m3 with a random 20% of entries deleted (mean of 6 draws)* | 23 | 8.2 (35%) | 14.7 (63%) | 16.3 (71%) | 20.5 (88%) | |

## Distance class: adjacent col

| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |
|---|---|---|---|---|---|---|
| `sheridan_e1780_m3` | 18 | 3 (17%) | 9 (50%) | 10 (56%) | 14 (78%) | 1.5 |
| `sheridan_m3` | 18 | 3 (17%) | 8 (44%) | 10 (56%) | 13 (72%) | 2.0 |
| `sheridan_e1789_m3` | 18 | 2 (11%) | 8 (44%) | 10 (56%) | 14 (78%) | 2.0 |
| `sheridan_e1790_m3` | 18 | 2 (11%) | 8 (44%) | 9 (50%) | 13 (72%) | 2.5 |
| `sheridan_e1797` | 18 | 2 (11%) | 3 (17%) | 6 (33%) | 11 (61%) | 4.0 |
| `sheridan_single1780` | 18 | 2 (11%) | 4 (22%) | 10 (56%) | 14 (78%) | 2.0 |
| `sheridan_single1789` | 18 | 1 (6%) | 5 (28%) | 7 (39%) | 14 (78%) | 3.5 |
| `johnson8vo` | 16 | 1 (6%) | 3 (19%) | 6 (38%) | 8 (50%) | 5.5 |
| `johnson_single1756` | 17 | 2 (12%) | 3 (18%) | 5 (29%) | 6 (35%) | 7 |
| `walker1791` | 18 | 0 (0%) | 4 (22%) | 5 (28%) | 12 (67%) | 4.0 |
| `entick1784` | 6 | 0 (0%) | 2 (33%) | 2 (33%) | 4 (67%) | 3.5 |
| `perry1788` | 0 | | | | | |
| `jones1798` | 11 | 2 (18%) | 3 (27%) | 3 (27%) | 4 (36%) | 6 |
| `kenrick1773` | 4 | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 12.5 |
| *Sheridan e1780_m3 with a random 10% of entries deleted (mean of 6 draws)* | 16 | 1.8 (12%) | 6.2 (39%) | 8.7 (55%) | 11.3 (72%) | |
| *Sheridan e1780_m3 with a random 15% of entries deleted (mean of 6 draws)* | 16 | 2.3 (15%) | 5.2 (33%) | 7.8 (51%) | 11.5 (74%) | |
| *Sheridan e1780_m3 with a random 20% of entries deleted (mean of 6 draws)* | 15 | 0.7 (5%) | 3.3 (23%) | 6.0 (41%) | 10.7 (73%) | |

## Distance class: 2-5 cols

| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |
|---|---|---|---|---|---|---|
| `sheridan_e1780_m3` | 74 | 13 (18%) | 27 (36%) | 37 (50%) | 48 (65%) | 2.5 |
| `sheridan_m3` | 74 | 6 (8%) | 21 (28%) | 28 (38%) | 47 (64%) | 4.0 |
| `sheridan_e1789_m3` | 74 | 6 (8%) | 20 (27%) | 28 (38%) | 45 (61%) | 4.0 |
| `sheridan_e1790_m3` | 71 | 7 (10%) | 17 (24%) | 20 (28%) | 36 (51%) | 5 |
| `sheridan_e1797` | 71 | 8 (11%) | 18 (25%) | 23 (32%) | 36 (51%) | 5 |
| `sheridan_single1780` | 70 | 7 (10%) | 20 (29%) | 25 (36%) | 44 (63%) | 4.0 |
| `sheridan_single1789` | 59 | 4 (7%) | 13 (22%) | 18 (31%) | 29 (49%) | 6 |
| `johnson8vo` | 53 | 2 (4%) | 7 (13%) | 12 (23%) | 28 (53%) | 5 |
| `johnson_single1756` | 54 | 6 (11%) | 10 (19%) | 19 (35%) | 30 (56%) | 5.0 |
| `walker1791` | 72 | 6 (8%) | 13 (18%) | 17 (24%) | 32 (44%) | 7.5 |
| `entick1784` | 49 | 1 (2%) | 2 (4%) | 5 (10%) | 15 (31%) | 10 |
| `perry1788` | 6 | 0 (0%) | 0 (0%) | 0 (0%) | 1 (17%) | 13.5 |
| `jones1798` | 50 | 1 (2%) | 5 (10%) | 6 (12%) | 18 (36%) | 8.0 |
| `kenrick1773` | 35 | 2 (6%) | 3 (9%) | 5 (14%) | 13 (37%) | 6 |
| *Sheridan e1780_m3 with a random 10% of entries deleted (mean of 6 draws)* | 70 | 10.2 (14%) | 20.3 (29%) | 28.2 (40%) | 42.7 (61%) | |
| *Sheridan e1780_m3 with a random 15% of entries deleted (mean of 6 draws)* | 68 | 8.5 (12%) | 17.5 (26%) | 25.2 (37%) | 40.7 (60%) | |
| *Sheridan e1780_m3 with a random 20% of entries deleted (mean of 6 draws)* | 66 | 5.8 (9%) | 14.8 (23%) | 23.0 (35%) | 38.2 (58%) | |

## Distance class: >5 cols

| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |
|---|---|---|---|---|---|---|
| `sheridan_e1780_m3` | 46 | 1 (2%) | 3 (7%) | 5 (11%) | 16 (35%) | 9.0 |
| `sheridan_m3` | 46 | 1 (2%) | 5 (11%) | 7 (15%) | 18 (39%) | 9.0 |
| `sheridan_e1789_m3` | 46 | 1 (2%) | 4 (9%) | 9 (20%) | 17 (37%) | 9.0 |
| `sheridan_e1790_m3` | 47 | 2 (4%) | 3 (6%) | 6 (13%) | 17 (36%) | 8 |
| `sheridan_e1797` | 46 | 1 (2%) | 2 (4%) | 7 (15%) | 12 (26%) | 9.0 |
| `sheridan_single1780` | 44 | 1 (2%) | 2 (5%) | 5 (11%) | 11 (25%) | 15.0 |
| `sheridan_single1789` | 50 | 2 (4%) | 4 (8%) | 6 (12%) | 14 (28%) | 11.5 |
| `johnson8vo` | 51 | 1 (2%) | 2 (4%) | 4 (8%) | 12 (24%) | 17 |
| `johnson_single1756` | 47 | 3 (6%) | 5 (11%) | 5 (11%) | 11 (23%) | 18 |
| `walker1791` | 43 | 0 (0%) | 1 (2%) | 2 (5%) | 9 (21%) | 17 |
| `entick1784` | 42 | 0 (0%) | 2 (5%) | 3 (7%) | 10 (24%) | 13.5 |
| `perry1788` | 33 | 0 (0%) | 0 (0%) | 0 (0%) | 1 (3%) | 42 |
| `jones1798` | 46 | 0 (0%) | 0 (0%) | 2 (4%) | 9 (20%) | 16.5 |
| `kenrick1773` | 41 | 0 (0%) | 2 (5%) | 2 (5%) | 4 (10%) | 27 |
| *Sheridan e1780_m3 with a random 10% of entries deleted (mean of 6 draws)* | 47 | 2.3 (5%) | 5.2 (11%) | 7.8 (17%) | 15.3 (33%) | |
| *Sheridan e1780_m3 with a random 15% of entries deleted (mean of 6 draws)* | 47 | 2.3 (5%) | 6.2 (13%) | 9.8 (21%) | 16.3 (35%) | |
| *Sheridan e1780_m3 with a random 20% of entries deleted (mean of 6 draws)* | 47 | 3.2 (7%) | 5.3 (11%) | 8.2 (17%) | 14.7 (31%) | |

## Distance class: all

| dictionary | n | exact | within ±1 | within ±2 | within ±5 | median abs. error |
|---|---|---|---|---|---|---|
| `sheridan_e1780_m3` | 169 | 34 (20%) | 62 (37%) | 80 (47%) | 107 (63%) | 3 |
| `sheridan_m3` | 169 | 25 (15%) | 57 (34%) | 73 (43%) | 107 (63%) | 3 |
| `sheridan_e1789_m3` | 169 | 24 (14%) | 55 (33%) | 75 (44%) | 105 (62%) | 3 |
| `sheridan_e1790_m3` | 167 | 24 (14%) | 51 (31%) | 61 (37%) | 95 (57%) | 4 |
| `sheridan_e1797` | 165 | 23 (14%) | 42 (25%) | 62 (38%) | 87 (53%) | 5 |
| `sheridan_single1780` | 163 | 28 (17%) | 50 (31%) | 67 (41%) | 98 (60%) | 4 |
| `sheridan_single1789` | 154 | 20 (13%) | 44 (29%) | 53 (34%) | 82 (53%) | 5.0 |
| `johnson8vo` | 144 | 12 (8%) | 31 (22%) | 43 (30%) | 70 (49%) | 6.0 |
| `johnson_single1756` | 137 | 20 (15%) | 28 (20%) | 39 (28%) | 64 (47%) | 6 |
| `walker1791` | 162 | 21 (13%) | 39 (24%) | 47 (29%) | 78 (48%) | 6.0 |
| `entick1784` | 107 | 1 (1%) | 12 (11%) | 16 (15%) | 39 (36%) | 10 |
| `perry1788` | 45 | 2 (4%) | 4 (9%) | 4 (9%) | 6 (13%) | 26 |
| `jones1798` | 125 | 8 (6%) | 21 (17%) | 25 (20%) | 47 (38%) | 8 |
| `kenrick1773` | 82 | 2 (2%) | 5 (6%) | 7 (9%) | 19 (23%) | 13.0 |
| *Sheridan e1780_m3 with a random 10% of entries deleted (mean of 6 draws)* | 160 | 25.7 (16%) | 50.7 (32%) | 66.3 (41%) | 94.3 (59%) | |
| *Sheridan e1780_m3 with a random 15% of entries deleted (mean of 6 draws)* | 155 | 22.2 (14%) | 45.8 (30%) | 62.3 (40%) | 90.8 (58%) | |
| *Sheridan e1780_m3 with a random 20% of entries deleted (mean of 6 draws)* | 151 | 17.8 (12%) | 38.2 (25%) | 53.5 (35%) | 84.0 (56%) | |

## Paired comparison on anchors located in both sequences

Sheridan = `sheridan_e1780_m3`. "S better" = anchors where Sheridan's absolute error is smaller; sign-test p is two-sided on the non-ties.

| control | common anchors | S exact / control exact | S within ±2 / control within ±2 | S better / tie / control better | sign-test p |
|---|---|---|---|---|---|
| `sheridan_m3` | 169 | 34 / 25 | 80 / 73 | 66 / 64 / 39 | 0.0108 |
| `sheridan_e1789_m3` | 169 | 34 / 24 | 80 / 75 | 66 / 60 / 43 | 0.0346 |
| `sheridan_e1790_m3` | 167 | 33 / 24 | 78 / 61 | 72 / 55 / 40 | 0.00322 |
| `sheridan_e1797` | 165 | 34 / 23 | 79 / 62 | 82 / 41 / 42 | 0.000416 |
| `sheridan_single1780` | 163 | 34 / 28 | 77 / 67 | 68 / 41 / 54 | 0.239 |
| `sheridan_single1789` | 154 | 32 / 20 | 71 / 53 | 80 / 28 / 46 | 0.00313 |
| `johnson8vo` | 144 | 30 / 12 | 68 / 43 | 82 / 22 / 40 | 0.00018 |
| `johnson_single1756` | 137 | 27 / 20 | 65 / 39 | 81 / 14 / 42 | 0.000556 |
| `walker1791` | 162 | 33 / 21 | 78 / 47 | 93 / 21 / 48 | 0.000188 |
| `entick1784` | 107 | 21 / 1 | 44 / 16 | 77 / 7 / 23 | 5.51e-08 |
| `perry1788` | 45 | 10 / 2 | 20 / 4 | 37 / 1 / 7 | 5.3e-06 |
| `jones1798` | 125 | 27 / 8 | 58 / 25 | 87 / 9 / 29 | 6.47e-08 |
| `kenrick1773` | 82 | 21 / 2 | 39 / 7 | 60 / 5 / 17 | 8.91e-07 |

## Same-column and adjacent-column exact hits: Sheridan against each control (Fisher exact, two-sided)

| control | same col: S exact/n vs control exact/n | p | adjacent col: S vs control | p |
|---|---|---|---|---|
| `sheridan_m3` | 17/31 vs 15/31 | 0.80 | 3/18 vs 3/18 | 1.00 |
| `sheridan_e1789_m3` | 17/31 vs 15/31 | 0.80 | 3/18 vs 2/18 | 1.00 |
| `sheridan_e1790_m3` | 17/31 vs 13/31 | 0.45 | 3/18 vs 2/18 | 1.00 |
| `sheridan_e1797` | 17/31 vs 12/30 | 0.31 | 3/18 vs 2/18 | 1.00 |
| `sheridan_single1780` | 17/31 vs 18/31 | 1.00 | 3/18 vs 2/18 | 1.00 |
| `sheridan_single1789` | 17/31 vs 13/27 | 0.79 | 3/18 vs 1/18 | 0.60 |
| `johnson8vo` | 17/31 vs 8/24 | 0.17 | 3/18 vs 1/16 | 0.60 |
| `johnson_single1756` | 17/31 vs 9/19 | 0.77 | 3/18 vs 2/17 | 1.00 |
| `walker1791` | 17/31 vs 15/29 | 1.00 | 3/18 vs 0/18 | 0.23 |
| `entick1784` | 17/31 vs 0/10 | 0.00 | 3/18 vs 0/6 | 0.55 |
| `perry1788` | 17/31 vs 2/6 | 0.40 | 3/18 vs 0/0 | n/a |
| `jones1798` | 17/31 vs 5/18 | 0.08 | 3/18 vs 2/11 | 1.00 |
| `kenrick1773` | 17/31 vs 0/2 | 0.23 | 3/18 vs 0/4 | 1.00 |

## Same-column pairs (no interpolation)

For every pair of clean anchors in one column: is entry2 - entry1 equal to the number of headword entries between the two words (best choice among homograph entries)? Full list with expected vs. actual: `same_column_pairs.tsv`.

| dictionary | pairs testable | pairs with the exact count |
|---|---|---|
| `sheridan_e1780_m3` | 17 | 13 |
| `sheridan_m3` | 17 | 12 |
| `sheridan_e1789_m3` | 17 | 12 |
| `sheridan_e1790_m3` | 17 | 11 |
| `sheridan_e1797` | 15 | 9 |
| `sheridan_single1780` | 17 | 12 |
| `sheridan_single1789` | 15 | 10 |
| `johnson8vo` | 12 | 4 |
| `johnson_single1756` | 11 | 7 |
| `walker1791` | 16 | 11 |
| `entick1784` | 5 | 0 |
| `perry1788` | 3 | 1 |
| `jones1798` | 9 | 4 |
| `kenrick1773` | 1 | 0 |
