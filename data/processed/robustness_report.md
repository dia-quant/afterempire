# Robustness report: currency, wrong coloniser, full sample

Generated 2026-12-17 by `pipeline/analyse_systems.py`. Descriptive only.

**Premium** = similarity to the country's own former coloniser minus its mean similarity to the other three colonisers (Britain, France, Portugal, the Netherlands), averaged over decades per country. Zero means the own coloniser is no more similar than a randomly chosen other coloniser. The permutation test reshuffles coloniser labels across the same countries 10,000 times; p is the share of reshuffles with a premium at least as large as observed.

## Key findings

1. **Removing the currency dimension does not change the result.** The coloniser-centred premium is 0.254 with currency and 0.278 without it in the 21 hand-coded countries, and 0.262 against 0.264 in the 85-country external-data sample. Currency ties are real (anchor premium +0.271) but are not what drives the overall score.
2. **The premium is carried by legal origin.** On its own, legal origin gives a coloniser-centred premium of +0.748 (full sample) and +0.876 (hand-coded). Remove it and the premium falls to 0.033 (hand-coded, p = 0.038) and 0.006 (full sample, p = 0.034): detectable, but small on a 0-1 scale.
3. **Economic policy shows no inheritance.** Planning regime (hand-coded) +0.002 (p = 0.45); state ownership (V-Dem, full sample) +0.004 (p = 0.20). Ex-colonies do not resemble their own coloniser's level of state control more than other colonisers' ex-colonies do.
4. **Planning institutions look inherited only against the coloniser frozen at independence.** Against static profiles the institution premium is +0.219; against profiles that change by decade it falls to +0.086 (p = 0.046). Former French colonies kept plan ministries after France itself stopped planning: inheritance of a model the coloniser later abandoned.
5. **UN voting shows a small own-coloniser alignment** (+0.014 in agreement share, p < 0.001). It is dwarfed by the bloc pattern: from the 1980s ex-colonies vote with the USSR/Russia far more often than with the US (`similarity_B3.csv`, column d_un).
6. **The 21 hand-coded countries are representative on these measures:** A-spec and B-spec premiums are of the same size. Sample: 99 ex-colonies sovereign after 1900; V-Dem omits 12 small island states, so state-ownership results cover fewer countries.

## Sample

- Ex-colonies sovereign after 1900: **99** (core 85, dominion 5, via_dominion 4, occupation_only 2, mixed 2, late 1).
- By former coloniser: GBR 65, FRA 25, PRT 6, NLD 2, GBRFRA 1.
- Groups: *core* = colonies, protectorates and mandates of the four; *dominion* = Canada, Australia, New Zealand, South Africa, Ireland; *via_dominion* = territories the dominions held for the Crown (Papua New Guinea, Namibia, Samoa, Nauru); *occupation_only* = Italian colonies under British administration (Libya, Eritrea); *mixed* = Somalia, Vanuatu (excluded from the placebo); *late* = Timor-Leste.
- Excluded holdings: 40 (still dependent, absorbed into other states, independent before 1900, or no rule by the four); list in `data/processed/robustness/excluded.csv`.

## Results

| spec | sample | countries | raw premium | reshuffled labels (null mean) | excess over null | permutation p | coloniser-centred premium | its p | own coloniser closest of the four |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 21 hand-coded | 21 | 0.181 | -0.013 | **0.194** | 0.0001 | **0.253** | 0.0001 | 70% |
| A2 | 21 hand-coded | 21 | 0.184 | -0.011 | **0.194** | 0.0001 | **0.254** | 0.0001 | 70% |
| A3 | 21 hand-coded | 21 | 0.195 | -0.019 | **0.214** | 0.0001 | **0.278** | 0.0001 | 60% |
| A4 | 21 hand-coded | 21 | 0.161 | -0.014 | **0.175** | 0.0001 | **0.231** | 0.0001 | 59% |
| A5 | 21 hand-coded | 21 | -0.001 | -0.025 | **0.024** | 0.0293 | **0.033** | 0.0385 | 18% |
| B1 | core ex-colonies | 85 | 0.196 | 0.004 | **0.192** | 0.0001 | **0.262** | 0.0001 | 69% |
| B1+ | all incl. dominions, mandates via dominions, occupations | 97 | 0.196 | 0.014 | **0.182** | 0.0001 | **0.264** | 0.0001 | 70% |
| B2 | core ex-colonies | 85 | 0.185 | 0.005 | **0.181** | 0.0001 | **0.264** | 0.0001 | 58% |
| B2+ | all incl. dominions, mandates via dominions, occupations | 97 | 0.188 | 0.016 | **0.173** | 0.0001 | **0.269** | 0.0001 | 61% |
| B3 | core ex-colonies | 73 | -0.014 | -0.019 | **0.005** | 0.0001 | **0.006** | 0.0336 | 17% |
| B3+ | all incl. dominions, mandates via dominions, occupations | 83 | -0.015 | -0.021 | **0.005** | 0.0001 | **0.009** | 0.0121 | 16% |

Specs: A1 as published; A2 after the coding check; A3 = A2 without currency; A4 = A3 with coloniser profiles that change by decade; A5 = A4 without legal origin. B1 = full-sample external measures (V-Dem state ownership, IRR currency anchor, La Porta legal origin, UN voting); B2 = B1 without currency; B3 = B2 without legal origin. '+' adds dominions, mandates held via dominions, occupations and Timor-Leste to the core sample.

## Which dimensions carry the premium

Mean own-minus-others gap per dimension (countries in brackets).

| spec | planning_regime | planning_institution | monetary_arrangement | anchor | state | legal_origin | un |
|---|---|---|---|---|---|---|---|
| A1 | -0.011 (21) | +0.112 (21) | +0.146 (21) |  |  | +0.683 (21) | -0.028 (21) |
| A2 | -0.011 (21) | +0.133 (21) | +0.139 (21) |  |  | +0.683 (21) | -0.029 (21) |
| A3 | -0.011 (21) | +0.133 (21) |  |  |  | +0.683 (21) | -0.029 (21) |
| A4 | +0.004 (21) | +0.019 (21) |  |  |  | +0.646 (21) | -0.029 (21) |
| A5 | +0.004 (21) | +0.019 (21) |  |  |  |  | -0.029 (21) |
| B1 |  |  |  | +0.231 (84) | +0.010 (73) | +0.524 (85) | -0.042 (85) |
| B1+ |  |  |  | +0.220 (94) | +0.007 (83) | +0.535 (97) | -0.041 (97) |
| B2 |  |  |  |  | +0.010 (73) | +0.524 (85) | -0.042 (85) |
| B2+ |  |  |  |  | +0.007 (83) | +0.535 (97) | -0.041 (97) |
| B3 |  |  |  |  | +0.009 (73) |  | -0.037 (73) |
| B3+ |  |  |  |  | +0.006 (83) |  | -0.036 (83) |

### Coloniser-centred premium by dimension (permutation p in brackets)

How much more a country resembles its own former coloniser on one dimension than other colonisers' ex-colonies resemble that coloniser, same decade.

| spec | planning_regime | planning_institution | monetary_arrangement | anchor | state | legal_origin | un |
|---|---|---|---|---|---|---|---|
| A1 | +0.002 (0.446) | +0.201 (0.005) | +0.165 (0.000) |  |  | +0.876 (0.000) | +0.009 (0.010) |
| A2 | +0.002 (0.450) | +0.219 (0.001) | +0.158 (0.000) |  |  | +0.876 (0.000) | +0.007 (0.013) |
| A3 | +0.002 (0.448) | +0.219 (0.001) |  |  |  | +0.876 (0.000) | +0.007 (0.013) |
| A4 | -0.001 (0.494) | +0.086 (0.046) |  |  |  | +0.825 (0.000) | +0.007 (0.013) |
| A5 | -0.001 (0.496) | +0.086 (0.044) |  |  |  |  | +0.007 (0.014) |
| B1 |  |  |  | +0.271 (0.000) | +0.004 (0.204) | +0.750 (0.000) | +0.014 (0.000) |
| B1+ |  |  |  | +0.260 (0.000) | +0.007 (0.146) | +0.760 (0.000) | +0.020 (0.000) |
| B2 |  |  |  |  | +0.004 (0.201) | +0.748 (0.000) | +0.014 (0.000) |
| B2+ |  |  |  |  | +0.007 (0.148) | +0.758 (0.000) | +0.020 (0.000) |
| B3 |  |  |  |  | +0.002 (0.228) |  | +0.010 (0.000) |
| B3+ |  |  |  |  | +0.001 (0.171) |  | +0.018 (0.000) |

## Premium by decade

| spec | 1950s | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s |
|---|---|---|---|---|---|---|---|
| A1 | 0.230 | 0.210 | 0.158 | 0.156 | 0.175 | 0.178 | 0.180 |
| A2 | 0.212 | 0.210 | 0.161 | 0.154 | 0.188 | 0.183 | 0.185 |
| A3 | 0.192 | 0.194 | 0.178 | 0.169 | 0.211 | 0.205 | 0.207 |
| A4 | 0.161 | 0.232 | 0.168 | 0.173 | 0.126 | 0.125 | 0.142 |
| A5 | 0.018 | 0.101 | 0.017 | 0.025 | -0.059 | -0.060 | -0.039 |
| B1 | 0.230 | 0.307 | 0.232 | 0.170 | 0.174 | 0.143 | 0.141 |
| B1+ | 0.238 | 0.308 | 0.227 | 0.165 | 0.169 | 0.143 | 0.141 |
| B2 | 0.128 | 0.181 | 0.157 | 0.155 | 0.169 | 0.182 | 0.178 |
| B2+ | 0.127 | 0.176 | 0.159 | 0.156 | 0.171 | 0.185 | 0.182 |
| B3 | 0.023 | 0.050 | 0.006 | -0.036 | -0.032 | -0.029 | -0.033 |
| B3+ | 0.016 | 0.047 | 0.004 | -0.038 | -0.033 | -0.030 | -0.033 |

## Premium by former coloniser

| spec | GBR | FRA | PRT | NLD |
|---|---|---|---|---|
| A1 | +0.144 (11) | +0.248 (7) | +0.193 (2) | +0.076 (1) |
| A2 | +0.156 (11) | +0.236 (7) | +0.193 (2) | +0.076 (1) |
| A3 | +0.178 (11) | +0.224 (7) | +0.241 (2) | +0.096 (1) |
| A4 | +0.162 (11) | +0.158 (7) | +0.216 (2) | +0.066 (1) |
| A5 | -0.099 (11) | +0.110 (7) | +0.177 (2) | -0.023 (1) |
| B1 | +0.191 (53) | +0.193 (25) | +0.185 (5) | +0.092 (2) |
| B1+ | +0.189 (64) | +0.193 (25) | +0.182 (6) | +0.092 (2) |
| B2 | +0.206 (53) | +0.103 (25) | +0.154 (5) | +0.122 (2) |
| B2+ | +0.201 (64) | +0.103 (25) | +0.153 (6) | +0.122 (2) |
| B3 | -0.032 (41) | -0.000 (25) | +0.064 (5) | +0.017 (2) |
| B3+ | -0.031 (50) | -0.000 (25) | +0.063 (6) | +0.017 (2) |

## Own coloniser, other colonisers, US and Soviet/Russian models by decade (B3, core sample)

Mean similarity on state ownership and UN voting.

| decade | own coloniser | other three | US | USSR/Russia |
|---|---|---|---|---|
| 1950s | 0.705 | 0.682 | 0.677 | 0.551 |
| 1960s | 0.702 | 0.652 | 0.618 | 0.590 |
| 1970s | 0.714 | 0.708 | 0.593 | 0.654 |
| 1980s | 0.629 | 0.665 | 0.457 | 0.711 |
| 1990s | 0.702 | 0.734 | 0.548 | 0.809 |
| 2000s | 0.729 | 0.758 | 0.483 | 0.844 |
| 2010s | 0.726 | 0.759 | 0.534 | 0.783 |
