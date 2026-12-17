# Data licences

## Afterempire's own data: CC BY 4.0
© 2026 Dia Atal. Licensed under the Creative Commons Attribution 4.0 International licence (https://creativecommons.org/licenses/by/4.0/). You may share and adapt it for any purpose, with credit:

> Atal, D. (2026). Afterempire: colonial holdings, trade flows and inherited development systems, 1800–2025.

This covers the curated files written for the project:
- `data/curated/holdings.csv`, `periods.csv`, `independence_overrides.csv`, `trade_codes.csv`
- `data/curated/systems_codings.csv`, `lineages.json`, `archive_sources.json`
- `data/curated/model_profiles_by_decade.csv`
- the holdings, systems and panel files built from them (`site/data/holdings.json`, `systems.json`, `systems_panel.csv`, and `data/processed/`), except the files listed below

## Code: MIT
Everything under `pipeline/`, `site/js/`, `site/css/`, the HTML pages and `.github/` is under the MIT licence in `LICENSE`.

## Third-party data keep their own licences

| Files | Derived from | Licence |
|---|---|---|
| `site/data/trade.json`, `site/data/trade_h/` (years 1800–1826) | RICardo | Open Database License 1.0 (share-alike) |
| `site/data/trade.json`, `site/data/trade_h/` (1827–2020) | CEPII TRADHIST and Gravity | Etalab Open Licence 2.0 (attribution) |
| `site/data/borders/` | historical-basemaps (A. Ourednik) | GPL-3.0 |
| `site/data/land.json`, `land_dots.json` | Natural Earth via world-atlas | public domain / ISC |
| UN agreement values in `systems.json` | Bailey, Strezhnev & Voeten | CC0 1.0 |
| Openness and government share in `systems.json` | Penn World Table 11.0 | CC BY 4.0 |
| Monetary checks in `systems_codings.csv`; anchor similarities in `data/processed/robustness/` | Ilzetzki, Reinhart & Rogoff (2019), Harvard Dataverse doi:10.7910/DVN/IDEXPY | CC0 1.0 |
| State-ownership checks in `systems_codings.csv`; `state` similarities in `data/processed/robustness/similarity_B*.csv` | V-Dem (Coppedge et al.) | CC BY-SA 4.0 (share-alike) |
| Legal-origin checks and similarities | La Porta, Lopez-de-Silanes & Shleifer (2008), as carried in CEPII Gravity | Etalab Open Licence 2.0 (attribution) |

Full citations are on the site's Archive page.
