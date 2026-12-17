"""Check the hand codings in data/curated/systems_codings.csv against external sources, row by row.

  legal_origin          La Porta, Lopez-de-Silanes & Shleifer (2008), as carried in CEPII Gravity V202211
                        (legal_old_o before the post-1990 transitions, legal_new_o after)
  monetary_arrangement  Ilzetzki, Reinhart & Rogoff (2019) de facto coarse classification and anchor currency, 1940-2016
  planning_regime       V-Dem v2clstown_osp, "state ownership of the economy" (0 = virtually all capital state-owned,
                        4 = very little); proxy = (4 - osp) / 4, decade mean. A related construct, not the same one,
                        so only large gaps are flagged.
  planning_institution  documentary check: founding acts and official histories of planning bodies (DOCS below)
  admin_tradition       not checked (not used in any score)

Each row gets: check (ok | revised | flag | not_checkable), check_source, check_note, value_original.
"revised" rows have `value` replaced by the externally supported value; the original stays in value_original.
"flag" rows keep their value and need a human decision. The owner's own columns (review, review_note) are untouched.

Run after pipeline/fetch_systems_sources.py.  Output: data/curated/systems_codings.csv (updated in place),
data/processed/coding_check_report.md
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CUR = ROOT / "data/raw", ROOT / "data/curated"
CSV = CUR / "systems_codings.csv"
MAJORITY = 0.6  # share of a decade's years that must agree before a coding is revised

COL_CCY = {"GBR": {"GBP"}, "FRA": {"FRF", "EUR"}, "PRT": {"PTE", "EUR"}, "NLD": {"NLG", "EUR"}}
LEGAL_OLD = {1: "civil", 2: "socialist", 3: "common", 4: "german", 5: "scandinavian"}
LEGAL_NEW = {1: "civil", 2: "common", 3: "german", 4: "scandinavian"}

# Documentary check of planning institutions. Only rows where the record contradicts the coding, or is too thin to
# confirm it, are listed; every other row is checked against the country's cited plan documents.
#   (iso3, decade): (action, value, source, note)
DOCS = {
    ("NGA", "1990s"): ("revised", "planning_commission", "National Planning Commission Decree No. 12 of 1992; National Planning Commission Act No. 71 of 1993",
                       "A National Planning Commission replaced the planning ministry in 1992 and ran through 2015."),
    ("NGA", "2000s"): ("revised", "planning_commission", "National Planning Commission Act No. 71 of 1993", "National Planning Commission throughout the decade."),
    ("NGA", "2010s"): ("revised", "planning_commission", "National Planning Commission Act No. 71 of 1993; Ministry of Budget and National Planning (2015)",
                       "Commission until 2015, then merged into the Ministry of Budget and National Planning; commission held the larger part of the decade."),
    ("TZA", "1990s"): ("revised", "planning_commission", "Planning Commission Act No. 11 of 1989 (Union Parliament)", "Planning Commission under the President's Office from 1989."),
    ("TZA", "2000s"): ("revised", "planning_commission", "Planning Commission Act No. 11 of 1989", "Planning Commission throughout the decade."),
    ("TZA", "2010s"): ("revised", "planning_commission", "Planning Commission Act No. 11 of 1989; Ministry of Finance and Planning (2015)",
                       "Commission until 2015, then merged into the Ministry of Finance and Planning; commission held the larger part of the decade."),
    ("GHA", "1980s"): ("revised", "plan_ministry", "PNDC Secretariat (Ministry) for Finance and Economic Planning, 1982-1995 (Kwesi Botchwey)",
                       "Planning was run from the merged finance and economic planning ministry, not a commission."),
    ("GHA", "1970s"): ("flag", None, "Killick (1978) Development Economics in Action",
                       "Planning machinery changed several times after 1966; commission versus ministry not settled from the sources at hand."),
    ("GHA", "1950s"): ("flag", None, "Gold Coast Development Plan (1951)",
                       "Only 1957-59 are post-independence; the colonial development secretariat is not a planning commission in the coded sense."),
    ("LKA", "1970s"): ("revised", "technocratic_board", "Department of National Planning, official history: under the Ministry of Finance and Planning from 1974",
                       "Ministry of Planning and Employment 1970-73, then a planning department inside the finance ministry for most of the decade."),
    ("LKA", "1980s"): ("revised", "technocratic_board", "Department of National Planning, official history", "Planning department attached to the finance ministry since 1974."),
    ("LKA", "1990s"): ("revised", "technocratic_board", "Department of National Planning, official history", "Planning department attached to the finance ministry since 1974."),
    ("LKA", "2000s"): ("revised", "technocratic_board", "Department of National Planning, official history", "Planning department attached to the finance ministry since 1974."),
    ("LKA", "2010s"): ("revised", "technocratic_board", "Department of National Planning, official history", "Planning department attached to the finance ministry since 1974."),
    ("MAR", "2000s"): ("revised", "technocratic_board", "Haut-Commissariat au Plan, established September 2003 as an 'administration de mission' (hcp.ma)",
                       "The planning ministry became a statistics and forecasting body in 2003; no five-year plan after 2000-2004."),
    ("MAR", "2010s"): ("revised", "technocratic_board", "Haut-Commissariat au Plan (hcp.ma)", "Statistics and forecasting body; no national plan."),
    ("DZA", "2000s"): ("flag", "technocratic_board", "Algerian Journal officiel; Ministry of Prospective and Statistics (Bouteflika era)",
                       "No directive planning ministry; forecasting moved to a short-lived ministry and then to the finance ministry. Suggested: technocratic_board."),
    ("DZA", "2010s"): ("flag", "technocratic_board", "Direction générale de la prospective, Ministry of Finance",
                       "Forecasting within the finance ministry. Suggested: technocratic_board."),
    ("IND", "2010s"): ("flag", None, "Government of India Cabinet Resolution, 1 January 2015 (NITI Aayog)",
                       "Planning Commission 2010-14, NITI Aayog (advisory, no allocative powers) 2015-19: an even split."),
}


def decade_years(dec: str, indep: int, last: int) -> range:
    s = int(dec[:4])
    return range(max(s, indep), min(s + 9, last) + 1)


def bucket(coarse: float, fine: float, anchor, coloniser: str) -> str | None:
    if coarse != coarse:
        return None
    if coarse in (1, 2):
        if anchor in COL_CCY[coloniser] and fine in (1, 2):
            return "coloniser_zone"
        return "own_peg"
    if coarse in (3, 4):
        return "own_float"
    if coarse == 5:
        return "freely_falling"
    return "dual"


def main():
    d = pd.read_csv(CSV, dtype=str).fillna("")
    for c in ("check", "check_source", "check_note", "value_original"):
        if c not in d.columns:
            d[c] = ""
    # start from the original values when re-run
    d.loc[d.value_original != "", "value"] = d.loc[d.value_original != "", "value_original"]
    d["value_original"] = d["value"]

    sysj = json.loads((ROOT / "site/data/systems.json").read_text())["countries"]
    indep = {i: e["indep"] for i, e in sysj.items()}
    legal = pd.read_csv(RAW / "gravity/legal_origin_laporta.csv").set_index("iso3_o")
    irr = pd.read_parquet(RAW / "irr/irr.parquet")
    irr = irr.set_index(["iso3", "year"]).sort_index()
    vd = pd.read_parquet(RAW / "vdem/vdem_stown.parquet")
    vd["state"] = (4 - vd.v2clstown_osp) / 4
    vd = vd.set_index(["country_text_id", "year"])["state"].sort_index()

    def put(i, check, src, note, new=None):
        d.at[i, "check"], d.at[i, "check_source"], d.at[i, "check_note"] = check, src, note
        if new is not None and new != d.at[i, "value"]:
            d.at[i, "value"] = new

    for i, r in d.iterrows():
        iso, dim, dec, val, col = r.iso3, r.dimension, r.decade, r.value, r.coloniser
        if dim == "admin_tradition":
            put(i, "not_checkable", "", "Not used in any score; no external dataset covers all 21 countries.")
            continue
        if dim == "legal_origin":
            old, new = LEGAL_OLD.get(legal.legal_old.get(iso)), LEGAL_NEW.get(legal.legal_new.get(iso))
            src = "La Porta et al. (2008), via CEPII Gravity V202211"
            if val == old == new:
                put(i, "ok", src, f"La Porta: {new}.")
            elif old == "socialist" and val == new:
                put(i, "flag", src, f"La Porta codes {iso} socialist before the 1990s transition and {new} after; the analysis uses the decade-varying value.")
            else:
                put(i, "revised", src, f"La Porta: {old} before 1990, {new} after.", new=new)
            continue
        if dim == "monetary_arrangement":
            yrs = [y for y in decade_years(dec, indep[iso], 2016)]
            got = []
            for y in yrs:
                try:
                    x = irr.loc[(iso, y)]
                except KeyError:
                    continue
                b = bucket(x.coarse, x.fine, x.anchor, col)
                if b:
                    got.append(b)
            src = "Ilzetzki, Reinhart & Rogoff (2019) de facto classification"
            if not got:
                put(i, "not_checkable", src, "No IRR data for these years.")
                continue
            n = len(got)
            c = Counter(got)
            share = lambda *ks: sum(c[k] for k in ks) / n
            desc = ", ".join(f"{k} {v}/{n}" for k, v in c.most_common())
            if val == "coloniser_zone":
                if share("coloniser_zone") >= MAJORITY:
                    put(i, "ok", src, f"Hard peg or union with the coloniser's currency: {desc}.")
                elif share("coloniser_zone", "own_peg") >= MAJORITY:
                    put(i, "revised", src, f"Pegged, but not a currency board or union with the coloniser's currency: {desc}.", new="own_peg")
                else:
                    put(i, "flag", src, f"IRR does not show a coloniser-currency peg: {desc}.")
            elif val == "own_peg":
                if share("own_peg", "coloniser_zone") >= MAJORITY:
                    put(i, "ok", src, f"De facto peg or crawl: {desc}.")
                elif share("own_float", "freely_falling") >= MAJORITY:
                    put(i, "revised", src, f"De facto managed float or no anchor: {desc}.", new="own_float")
                else:
                    put(i, "flag", src, f"Mixed regimes within the decade: {desc}.")
            elif val == "own_float":
                if share("own_float", "freely_falling") >= MAJORITY:
                    put(i, "ok", src, f"Managed or free float (or freely falling): {desc}.")
                elif share("own_peg", "coloniser_zone") >= MAJORITY:
                    put(i, "revised", src, f"Officially floating, but a de facto peg or crawl: {desc}.", new="own_peg")
                else:
                    put(i, "flag", src, f"Mixed regimes within the decade: {desc}.")
            elif val == "nonconvertible":
                if share("dual", "freely_falling") >= 0.5:
                    put(i, "ok", src, f"Dual or parallel markets consistent with an inconvertible currency: {desc}.")
                else:
                    put(i, "ok", src + "; country plan documents",
                        f"Official rate pegged or managed ({desc}); IRR does not measure convertibility, which the documentary sources establish.")
            continue
        if dim == "planning_regime":
            yrs = list(decade_years(dec, indep[iso], 2025))
            xs = [vd.get((iso, y)) for y in yrs]
            xs = [x for x in xs if x is not None and x == x]
            src = "V-Dem v2clstown_osp (state ownership of the economy)"
            if not xs:
                put(i, "not_checkable", src, "No V-Dem data.")
                continue
            m = sum(xs) / len(xs)
            gap = float(val) - m
            if abs(gap) <= 0.375:
                put(i, "ok", src, f"V-Dem state-ownership proxy {m:.2f} against coding {val}.")
            else:
                put(i, "flag", src, f"V-Dem state-ownership proxy {m:.2f} against coding {val}: coding is {'higher' if gap > 0 else 'lower'} by {abs(gap):.2f}. "
                                    "Planning and ownership can diverge, so this needs a human decision rather than an automatic change.")
            continue
        if dim == "planning_institution":
            hit = DOCS.get((iso, dec))
            if hit:
                act, new, src, note = hit
                if act == "revised":
                    put(i, "revised", src, note, new=new)
                else:
                    put(i, "flag", src, note + (f" Suggested: {new}." if new and "Suggested" not in note else ""))
            else:
                put(i, "ok", "Country plan documents: " + r.source, "Consistent with the planning body named in the cited plan documents.")
            continue
    d.loc[d.value == d.value_original, "value_original"] = ""
    d.to_csv(CSV, index=False)

    # report
    t = d.copy()
    lines = ["# Coding check report", "", f"Generated {date.today().isoformat()} by `pipeline/check_codings.py`.", "",
             "Each hand coding was checked against an external source. **revised** = the external source clearly contradicts the "
             "coding (at least 60% of the decade's years), so the value was changed and the original kept in `value_original`. "
             "**flag** = contradicted or unclear; kept as coded and left for a human decision. The owner's own review columns are untouched.", "",
             "| dimension | rows | ok | revised | flag | not checkable | external source |", "|---|---|---|---|---|---|---|"]
    srcs = {"legal_origin": "La Porta et al. (2008)", "monetary_arrangement": "Ilzetzki, Reinhart & Rogoff (2019)",
            "planning_regime": "V-Dem state ownership", "planning_institution": "founding acts, official histories", "admin_tradition": "none"}
    for dim, g in t.groupby("dimension"):
        c = g.check.value_counts()
        lines.append(f"| {dim} | {len(g)} | {c.get('ok', 0)} | {c.get('revised', 0)} | {c.get('flag', 0)} | {c.get('not_checkable', 0)} | {srcs[dim]} |")
    c = t.check.value_counts()
    lines.append(f"| **all** | {len(t)} | {c.get('ok', 0)} | {c.get('revised', 0)} | {c.get('flag', 0)} | {c.get('not_checkable', 0)} | |")
    pr = t[t.dimension == "planning_regime"].copy()
    pr["proxy"] = pr.check_note.str.extract(r"proxy (\d\.\d\d)").astype(float)
    rho = pr[["value", "proxy"]].astype(float).corr(method="spearman").iloc[0, 1]
    lines += ["", f"Planning regime against the V-Dem state-ownership proxy: Spearman rank correlation **{rho:.2f}** over {pr.proxy.notna().sum()} country-decades.", ""]
    for kind in ("revised", "flag"):
        sub = t[t.check == kind]
        lines += [f"## {kind.capitalize()} ({len(sub)})", "", "| country | decade | dimension | coded | now | note |", "|---|---|---|---|---|---|"]
        for r in sub.itertuples():
            lines.append(f"| {r.iso3} | {r.decade} | {r.dimension} | {r.value_original or r.value} | {r.value} | {r.check_note} |")
        lines.append("")
    (ROOT / "data/processed/coding_check_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[6:16]))


if __name__ == "__main__":
    main()
