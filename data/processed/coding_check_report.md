# Coding check report

Generated 2026-12-17 by `pipeline/check_codings.py`.

Each hand coding was checked against an external source. **revised** = the external source clearly contradicts the coding (at least 60% of the decade's years), so the value was changed and the original kept in `value_original`. **flag** = contradicted or unclear; kept as coded and left for a human decision. The owner's own review columns are untouched.

| dimension | rows | ok | revised | flag | not checkable | external source |
|---|---|---|---|---|---|---|
| admin_tradition | 21 | 0 | 0 | 0 | 21 | none |
| legal_origin | 21 | 19 | 0 | 2 | 0 | La Porta et al. (2008) |
| monetary_arrangement | 133 | 83 | 44 | 6 | 0 | Ilzetzki, Reinhart & Rogoff (2019) |
| planning_institution | 133 | 114 | 14 | 5 | 0 | founding acts, official histories |
| planning_regime | 133 | 129 | 0 | 4 | 0 | V-Dem state ownership |
| **all** | 441 | 345 | 58 | 17 | 21 | |

Planning regime against the V-Dem state-ownership proxy: Spearman rank correlation **0.59** over 133 country-decades.

## Revised (58)

| country | decade | dimension | coded | now | note |
|---|---|---|---|---|---|
| IND | 1990s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| IND | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 9/10, own_float 1/10. |
| PAK | 1980s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 6/10, own_peg 4/10. |
| PAK | 1990s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/10, own_float 3/10. |
| PAK | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| PAK | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| BGD | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| BGD | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| LKA | 1970s | planning_institution | planning_commission | technocratic_board | Ministry of Planning and Employment 1970-73, then a planning department inside the finance ministry for most of the decade. |
| LKA | 1980s | planning_institution | planning_commission | technocratic_board | Planning department attached to the finance ministry since 1974. |
| LKA | 1990s | planning_institution | planning_commission | technocratic_board | Planning department attached to the finance ministry since 1974. |
| LKA | 2000s | planning_institution | planning_commission | technocratic_board | Planning department attached to the finance ministry since 1974. |
| LKA | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 9/10, own_float 1/10. |
| LKA | 2010s | planning_institution | planning_commission | technocratic_board | Planning department attached to the finance ministry since 1974. |
| LKA | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| MMR | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 6/7, own_float 1/7. |
| SGP | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 7/10, coloniser_zone 3/10. |
| SGP | 1980s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 10/10. |
| SGP | 1990s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 10/10. |
| SGP | 2000s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 10/10. |
| SGP | 2010s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 7/7. |
| IDN | 1950s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 8/10, freely_falling 2/10. |
| IDN | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 6/10, own_peg 2/10, freely_falling 2/10. |
| IDN | 1990s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 8/10, freely_falling 1/10, own_float 1/10. |
| IDN | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 6/7, own_float 1/7. |
| GHA | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: freely_falling 6/10, coloniser_zone 2/10, own_float 2/10. |
| GHA | 1980s | planning_institution | planning_commission | plan_ministry | Planning was run from the merged finance and economic planning ministry, not a commission. |
| GHA | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 9/10, freely_falling 1/10. |
| NGA | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 8/10, coloniser_zone 2/10. |
| NGA | 1980s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 8/10, freely_falling 2/10. |
| NGA | 1990s | planning_institution | plan_ministry | planning_commission | A National Planning Commission replaced the planning ministry in 1992 and ran through 2015. |
| NGA | 2000s | planning_institution | plan_ministry | planning_commission | National Planning Commission throughout the decade. |
| NGA | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 6/10, own_float 4/10. |
| NGA | 2010s | planning_institution | plan_ministry | planning_commission | Commission until 2015, then merged into the Ministry of Budget and National Planning; commission held the larger part of the decade. |
| NGA | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 5/7, freely_falling 2/7. |
| KEN | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| KEN | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| TZA | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 7/10, coloniser_zone 2/10, freely_falling 1/10. |
| TZA | 1980s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 9/10, freely_falling 1/10. |
| TZA | 1990s | planning_institution | plan_ministry | planning_commission | Planning Commission under the President's Office from 1989. |
| TZA | 2000s | planning_institution | plan_ministry | planning_commission | Planning Commission throughout the decade. |
| TZA | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 8/10, own_float 2/10. |
| TZA | 2010s | planning_institution | plan_ministry | planning_commission | Commission until 2015, then merged into the Ministry of Finance and Planning; commission held the larger part of the decade. |
| TZA | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| GIN | 1990s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| GIN | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/10, own_float 3/10. |
| GIN | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| DZA | 1960s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 6/8, coloniser_zone 2/8. |
| DZA | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| DZA | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| TUN | 1950s | monetary_arrangement | coloniser_zone | own_peg | Pegged, but not a currency board or union with the coloniser's currency: own_peg 3/4, coloniser_zone 1/4. |
| TUN | 2000s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 10/10. |
| TUN | 2010s | monetary_arrangement | own_float | own_peg | Officially floating, but a de facto peg or crawl: own_peg 7/7. |
| MAR | 1970s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 7/10, coloniser_zone 3/10. |
| MAR | 1980s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 10/10. |
| MAR | 1990s | monetary_arrangement | own_peg | own_float | De facto managed float or no anchor: own_float 10/10. |
| MAR | 2000s | planning_institution | plan_ministry | technocratic_board | The planning ministry became a statistics and forecasting body in 2003; no five-year plan after 2000-2004. |
| MAR | 2010s | planning_institution | plan_ministry | technocratic_board | Statistics and forecasting body; no national plan. |

## Flag (17)

| country | decade | dimension | coded | now | note |
|---|---|---|---|---|---|
| IND | 2010s | planning_institution | planning_commission | planning_commission | Planning Commission 2010-14, NITI Aayog (advisory, no allocative powers) 2015-19: an even split. |
| IND | 2010s | monetary_arrangement | own_float | own_float | Mixed regimes within the decade: own_peg 4/7, own_float 3/7. |
| PAK | 1960s | monetary_arrangement | own_peg | own_peg | Mixed regimes within the decade: dual 10/10. |
| MMR | static | legal_origin | common | common | La Porta codes MMR socialist before the 1990s transition and common after; the analysis uses the decade-varying value. |
| IDN | 1960s | planning_regime | 0.75 | 0.75 | V-Dem state-ownership proxy 0.33 against coding 0.75: coding is higher by 0.42. Planning and ownership can diverge, so this needs a human decision rather than an automatic change. |
| VNM | static | legal_origin | civil | civil | La Porta codes VNM socialist before the 1990s transition and civil after; the analysis uses the decade-varying value. |
| VNM | 1950s | planning_regime | 1 | 1 | V-Dem state-ownership proxy 0.58 against coding 1: coding is higher by 0.42. Planning and ownership can diverge, so this needs a human decision rather than an automatic change. |
| GHA | 1950s | planning_institution | planning_commission | planning_commission | Only 1957-59 are post-independence; the colonial development secretariat is not a planning commission in the coded sense. |
| GHA | 1970s | planning_institution | planning_commission | planning_commission | Planning machinery changed several times after 1966; commission versus ministry not settled from the sources at hand. |
| GIN | 1980s | monetary_arrangement | own_peg | own_peg | Mixed regimes within the decade: own_peg 4/10, own_float 3/10, dual 3/10. |
| DZA | 1990s | planning_regime | 0.25 | 0.25 | V-Dem state-ownership proxy 0.83 against coding 0.25: coding is lower by 0.58. Planning and ownership can diverge, so this needs a human decision rather than an automatic change. |
| DZA | 1990s | monetary_arrangement | own_float | own_float | Mixed regimes within the decade: own_peg 5/10, own_float 4/10, freely_falling 1/10. |
| DZA | 2000s | planning_institution | plan_ministry | plan_ministry | No directive planning ministry; forecasting moved to a short-lived ministry and then to the finance ministry. Suggested: technocratic_board. |
| DZA | 2010s | planning_institution | plan_ministry | plan_ministry | Forecasting within the finance ministry. Suggested: technocratic_board. |
| TUN | 1950s | planning_regime | 0.25 | 0.25 | V-Dem state-ownership proxy 0.68 against coding 0.25: coding is lower by 0.43. Planning and ownership can diverge, so this needs a human decision rather than an automatic change. |
| AGO | 2000s | monetary_arrangement | own_float | own_float | Mixed regimes within the decade: freely_falling 5/10, own_peg 5/10. |
| MOZ | 2010s | monetary_arrangement | own_float | own_float | Mixed regimes within the decade: own_peg 4/7, freely_falling 2/7, own_float 1/7. |
