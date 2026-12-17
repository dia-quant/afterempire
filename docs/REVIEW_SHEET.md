# Reviewing the development codings (no code needed)

Open `data/curated/systems_codings.csv` in Excel, Numbers or Google Sheets. One row = one country × decade × dimension.

| Column | Meaning |
|---|---|
| value | the coding (planning regime: 0 none · 0.25 limited · 0.5 indicative · 0.75 comprehensive · 1 central) |
| source | where it comes from |
| confidence | drafter's rating |
| check | result of the external check (`pipeline/check_codings.py`): ok, revised, flag or not_checkable |
| check_source | the external source used |
| check_note | what the source shows |
| value_original | the drafted value, when the check revised it (the analysis uses `value`) |
| **review** | write `ok` or `flag` |
| **review_note** | anything you'd change, and why |

Qualitative lineage shares and evidence notes are in `data/curated/lineages.json` (one block per country). Comment on them in a review note or a GitHub issue.

**Start with the rows where `check` is `flag`** (17 rows; listed in `data/processed/coding_check_report.md`): the external source contradicts or cannot settle the coding, so they need your decision. Then spot-check some `revised` rows. If you disagree with a revision, put the value you want in `value` and say why in `review_note`; `check_codings.py` re-applies its revisions when re-run, so also add the row to its `DOCS` table or tell Claude.

After editing, run `python pipeline/build_systems.py` (or ask Claude to). The site shows the count of reviewed and flagged rows on Inherited Systems.
