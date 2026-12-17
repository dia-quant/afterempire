"""Robustness analysis for the development-systems layer (for the research paper; does not change the site).

Questions
  1. Does the inheritance result survive once the currency dimension is removed?
  2. Do ex-colonies resemble their OWN former coloniser more than the other three colonisers ("wrong-coloniser" placebo)?
  3. Does it hold in the full sample of ex-colonies of Britain, France, Portugal and the Netherlands, not only the 21 hand-coded files?

Tier A (21 hand-coded countries)
  A1  as published: static coloniser profiles (c. decolonisation), original hand codings, all dimensions
  A2  as A1 with the codings after the external check (pipeline/check_codings.py)
  A3  A2 without the monetary dimension
  A4  A3 with coloniser and model profiles that change by decade (data/curated/model_profiles_by_decade.csv)
  A5  A4 without legal origin (policy and UN voting only)
Tier B (every ex-colony with data; external datasets only, same measure for colonies and colonisers, by decade)
  B1  state ownership (V-Dem), monetary anchor (IRR), legal origin (La Porta), UN voting agreement
  B2  B1 without the monetary anchor
  B3  B2 without legal origin (state ownership and UN voting only)

Similarity to a model on each dimension is in [0, 1]; a spec's similarity is the mean over its available dimensions
(at least two). Placebo statistic: premium = similarity to own former coloniser minus mean similarity to the other three.
Country-level premium = mean over decades. Tests: one-sample t on country premiums, sign share, and a permutation test
that reshuffles coloniser labels across the countries of the sample (10,000 draws, seed 1).

Output: data/processed/robustness/*.csv and data/processed/robustness_report.md
Run after pipeline/fetch_systems_sources.py and pipeline/check_codings.py.
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CUR, OUT = ROOT / "data/raw", ROOT / "data/curated", ROOT / "data/processed/robustness"
DECADES = ["1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s"]
FOCUS = ["GBR", "FRA", "PRT", "NLD"]
MODELS = FOCUS + ["SUN", "USA"]
UN_CODE = {"GBR": "GBR", "FRA": "FRA", "PRT": "PRT", "NLD": "NLD", "SUN": "RUS", "USA": "USA"}
VDEM_CODE = {"SUN": "RUS"}
CCY = {"GBR": {"GBP"}, "FRA": {"FRF", "EUR"}, "PRT": {"PTE", "EUR"}, "NLD": {"NLG", "EUR"}, "USA": {"USD"}, "SUN": {"RUB"}}
LEGAL_OLD = {1: "civil", 2: "socialist", 3: "common", 4: "german", 5: "scandinavian"}
LEGAL_NEW = {1: "civil", 2: "common", 3: "german", 4: "scandinavian"}
N_PERM, SEED = 10_000, 1

# Institution similarity between categories (symmetric), used with profiles that change by decade.
# Built from the published affinity table in lineages.json, made symmetric.
INST = ["central_committee", "plan_ministry", "planning_commission", "technocratic_board", "advisory", "none"]
_pairs = {("central_committee", "plan_ministry"): 0.5, ("central_committee", "planning_commission"): 0.5,
          ("plan_ministry", "planning_commission"): 0.5, ("plan_ministry", "technocratic_board"): 0.25,
          ("planning_commission", "technocratic_board"): 0.5, ("planning_commission", "advisory"): 0.25,
          ("technocratic_board", "advisory"): 0.5, ("technocratic_board", "none"): 0.5, ("advisory", "none"): 0.25}
INST_SIM = {(a, b): 1.0 if a == b else _pairs.get((a, b), _pairs.get((b, a), 0.0)) for a in INST for b in INST}

# ---------------------------------------------------------------- sample
GROUP = {
    **{i: "dominion" for i in ("CAN", "AUS", "NZL", "ZAF", "IRL")},
    **{i: "via_dominion" for i in ("PNG", "NAM", "WSM", "NRU")},
    **{i: "occupation_only" for i in ("LBY", "ERI")},
    **{i: "mixed" for i in ("SOM", "VUT")},  # Somalia: British Somaliland + Italian trust; Vanuatu: Anglo-French condominium
    "TLS": "late",
}
EXCLUDE = {"GNQ": "Spanish colony; British only at Fernando Po, 1827-58",
           "PSE": "British mandate with no single successor state",
           "HKG": "returned to China (1997); not a sovereign state", "MAC": "returned to China (1999); not a sovereign state",
           "CHN": "leased enclaves (Weihai, Guangzhouwan) returned to China"}
RULERS = set(["GBR", "FRA", "PRT", "NLD", "AUS", "NZL", "ZAF", "GBRFRA"])  # rule that counts towards 'seen' before independence
VIA = {"PNG": "GBR", "NAM": "GBR", "WSM": "GBR", "NRU": "GBR"}  # territories held by the dominions for the Crown
MAIN = {"IND": "ind", "GHA": "gha", "MYS": "fms", "ZAF": "cap", "CMR": "cmr", "TGO": "tgo", "IDN": "idn", "CAN": "can",
        "TTO": "tri", "VNM": "vnm_n", "SOM": "som", "PNG": "pap", "TZA": "tza", "NGA": "nga", "YEM": "ade", "BEN": "ben"}


def yr(s: str):
    s = s.strip()
    return None if not s else int(s.split("-")[0])


def build_sample():
    holdings = {r["holding_id"]: r for r in csv.DictReader(open(CUR / "holdings.csv", encoding="utf-8"))}
    periods = defaultdict(list)
    for r in csv.DictReader(open(CUR / "periods.csv", encoding="utf-8")):
        periods[r["holding_id"]].append((yr(r["start"]), yr(r["end"]), r["controller"]))
    for v in periods.values():
        v.sort(key=lambda p: p[0])
    override = {r["holding_id"]: int(r["year"]) for r in csv.DictReader(open(CUR / "independence_overrides.csv", encoding="utf-8"))}
    by_iso = defaultdict(list)
    for hid, h in holdings.items():
        by_iso[h["iso3"]].append(hid)
    rows, dropped = [], []
    for iso, hids in sorted(by_iso.items()):
        hid = MAIN.get(iso) or (hids[0] if len(hids) == 1 else None)
        if not hid:
            dropped.append((iso, "several holdings, none chosen as the main one"))
            continue
        seen, indep = False, None
        for s, e, c in periods[hid]:
            if c in RULERS:
                seen = True
            elif c == "SOV" and seen and s >= 1800 and indep is None:
                indep = s
        indep = override.get(hid, indep)
        if not indep:
            dropped.append((iso, "never sovereign (still dependent or absorbed)"))
            continue
        col = None
        for s, e, c in periods[hid]:
            if s < indep and (c in FOCUS or c == "GBRFRA"):
                col = c
        col = VIA.get(iso, col)
        if iso in EXCLUDE:
            dropped.append((iso, EXCLUDE[iso]))
            continue
        if not col:
            dropped.append((iso, "no British, French, Portuguese or Dutch rule before independence"))
            continue
        if indep < 1900:
            dropped.append((iso, f"independent in {indep}, before 1900"))
            continue
        rows.append({"iso3": iso, "name": holdings[hid]["name"], "coloniser": col, "indep": indep, "group": GROUP.get(iso, "core")})
    return pd.DataFrame(rows), dropped


# ---------------------------------------------------------------- external data by decade
def dec_years(dec: str, indep: int | None = None, last: int = 2025) -> range:
    s = int(dec[:4])
    return range(max(s, indep or s), min(s + 9, last) + 1)


def load():
    un = pd.read_parquet(RAW / "unvotes/agree_ref.parquet")
    un = un.groupby(["iso3c", "ref", "year"]).agree.mean()
    vd = pd.read_parquet(RAW / "vdem/vdem_stown.parquet")
    vd["state"] = (4 - vd.v2clstown_osp) / 4
    vd = vd.set_index(["country_text_id", "year"]).state
    irr = pd.read_parquet(RAW / "irr/irr.parquet").set_index(["iso3", "year"]).sort_index()
    leg = pd.read_csv(RAW / "gravity/legal_origin_laporta.csv").set_index("iso3_o")
    return un, vd, irr, leg


def mean_over(series, keys):
    vals = [series.get(k) for k in keys]
    vals = [float(v) for v in vals if v is not None and v == v]
    return sum(vals) / len(vals) if vals else None


def legal_of(leg, iso, dec):
    if iso == "SUN":
        return "socialist" if dec < "1990s" else "civil"
    if iso == "USA":
        return "common"
    if iso not in leg.index:
        return None
    code = leg.legal_old.get(iso) if dec < "1990s" else leg.legal_new.get(iso)
    table = LEGAL_OLD if dec < "1990s" else LEGAL_NEW
    return table.get(code) if code == code else None


def anchor_share(irr, iso, dec, indep, model):
    """Share of the decade's years in which iso's currency was pegged or crawling (IRR coarse 1-2) to the model's currency."""
    n = k = 0
    for y in dec_years(dec, indep, 2016):
        try:
            x = irr.loc[(iso, y)]
        except KeyError:
            continue
        if x.coarse != x.coarse:
            continue
        n += 1
        if x.coarse in (1, 2) and x.anchor in CCY[model]:
            k += 1
    return k / n if n else None


# ---------------------------------------------------------------- Tier A (hand codings)
def tier_a(sample, un):
    lin = json.loads((CUR / "lineages.json").read_text(encoding="utf-8"))
    static_models, inst_aff, mon_aff = lin["models"], lin["institution_affinity"], lin["monetary_affinity"]
    dyn = pd.read_csv(CUR / "model_profiles_by_decade.csv").set_index(["model", "decade"])
    cod = pd.read_csv(CUR / "systems_codings.csv", dtype=str).fillna("")
    leg_static = {r.iso3: r.value for r in cod[cod.dimension == "legal_origin"].itertuples()}
    pub = json.loads((ROOT / "site/data/systems.json").read_text())["countries"]

    def codes(original: bool):
        h = defaultdict(dict)
        for r in cod[cod.decade != "static"].itertuples():
            v = r.value_original if (original and r.value_original) else r.value
            h[(r.iso3, r.decade)][r.dimension] = float(v) if r.dimension == "planning_regime" else v
        return h

    def static_sim(dim, a, m, col):
        mm = static_models[m]
        if dim == "planning_regime":
            return 1 - abs(a - mm["planning_regime"])
        if dim == "planning_institution":
            return inst_aff.get(a, {}).get(m, 0.0)
        if dim == "monetary_arrangement":
            aff = mon_aff.get(a, {})
            if m == col and "_coloniser" in aff:
                return aff["_coloniser"]
            return aff.get(m, 0.0) if a != "coloniser_zone" else 0.0

    def dyn_sim(dim, a, m, dec):
        p = dyn.loc[(m, dec)]
        if dim == "planning_regime":
            return 1 - abs(a - float(p.planning_regime))
        if dim == "planning_institution":
            return INST_SIM[(a, p.planning_institution)]

    legal_dec = {"GBR": "common", "FRA": "civil", "PRT": "civil", "NLD": "civil", "USA": "common"}
    _, _, _, leg = load()
    specs = {}
    for spec in ("A1", "A2", "A3", "A4", "A5"):
        rows = []
        if spec == "A1":  # straight from the published file
            for iso, e in pub.items():
                if not e["curated"]:
                    continue
                for dec, r in e["decades"].items():
                    for m in MODELS:
                        p = r["sim"].get(m, {})
                        if len(p) >= 2:
                            rows.append({"iso3": iso, "decade": dec, "model": m, "sim": sum(p.values()) / len(p), **{f"d_{k}": v for k, v in p.items()}})
            specs[spec] = pd.DataFrame(rows)
            continue
        h = codes(original=False)
        for iso, e in pub.items():
            if not e["curated"]:
                continue
            col, ind = e["coloniser"], e["indep"]
            for dec in DECADES:
                if int(dec[:4]) + 9 < ind or (iso, dec) not in h:
                    continue
                c = h[(iso, dec)]
                for m in MODELS:
                    parts = {}
                    dims = ["planning_regime", "planning_institution"] + (["monetary_arrangement"] if spec == "A2" else [])
                    for dim in dims:
                        if dim not in c:
                            continue
                        parts[dim] = dyn_sim(dim, c[dim], m, dec) if spec in ("A4", "A5") else static_sim(dim, c[dim], m, col)
                    if spec != "A5":
                        if spec in ("A4",):
                            mine = legal_of(leg, iso, dec)
                            theirs = legal_of(leg, m, dec) if m in ("SUN", "USA") else legal_dec[m]
                        else:
                            mine, theirs = leg_static[iso], static_models[m]["legal_origin"]
                        parts["legal_origin"] = float(mine == theirs)
                    u = mean_over(un, [(iso, UN_CODE[m], y) for y in dec_years(dec)])
                    if u is not None:
                        parts["un"] = u
                    if len(parts) >= 2:
                        rows.append({"iso3": iso, "decade": dec, "model": m, "sim": sum(parts.values()) / len(parts), **{f"d_{k}": v for k, v in parts.items()}})
        specs[spec] = pd.DataFrame(rows)
    cols = {i: e["coloniser"] for i, e in pub.items() if e["curated"]}
    return specs, cols


# ---------------------------------------------------------------- Tier B (external datasets only)
def tier_b(sample, un, vd, irr, leg):
    specs = {k: [] for k in ("B1", "B2", "B3")}
    for r in sample.itertuples():
        for dec in DECADES:
            if int(dec[:4]) + 9 < r.indep:
                continue
            yrs = dec_years(dec, r.indep)
            own_state = mean_over(vd, [(r.iso3, y) for y in yrs])
            own_legal = legal_of(leg, r.iso3, dec)
            for m in MODELS:
                parts = {}
                ms = mean_over(vd, [(VDEM_CODE.get(m, m), y) for y in yrs])
                if own_state is not None and ms is not None:
                    parts["state"] = 1 - abs(own_state - ms)
                a = anchor_share(irr, r.iso3, dec, r.indep, m)
                if a is not None:
                    parts["anchor"] = a
                ml = legal_of(leg, m, dec)
                if own_legal and ml:
                    parts["legal_origin"] = float(own_legal == ml)
                u = mean_over(un, [(r.iso3, UN_CODE[m], y) for y in yrs])
                if u is not None:
                    parts["un"] = u
                for spec, drop in (("B1", set()), ("B2", {"anchor"}), ("B3", {"anchor", "legal_origin"})):
                    p = {k: v for k, v in parts.items() if k not in drop}
                    if len(p) >= 2:
                        specs[spec].append({"iso3": r.iso3, "decade": dec, "model": m, "sim": sum(p.values()) / len(p), **{f"d_{k}": v for k, v in p.items()}})
    return {k: pd.DataFrame(v) for k, v in specs.items()}


# ---------------------------------------------------------------- placebo
def premiums(df: pd.DataFrame, col_of: dict) -> pd.DataFrame:
    """Per country-decade: own-coloniser similarity minus mean similarity to the other three colonisers."""
    w = df.pivot_table(index=["iso3", "decade"], columns="model", values="sim")
    out = []
    for (iso, dec), r in w.iterrows():
        col = col_of.get(iso)
        if col not in FOCUS or any(pd.isna(r.get(m)) for m in FOCUS):
            continue
        others = [r[m] for m in FOCUS if m != col]
        near = max(("own" if col else None, r[col]), *(("SUN", r.get("SUN")), ("USA", r.get("USA"))), key=lambda t: -1 if t[1] != t[1] or t[1] is None else t[1])[0]
        out.append({"iso3": iso, "decade": dec, "coloniser": col, "own": r[col], "others": float(np.mean(others)),
                    "premium": r[col] - float(np.mean(others)), "rank_own": 1 + sum(o > r[col] for o in others),
                    "usa": r.get("USA"), "sun": r.get("SUN"), "nearest_of_3": near})
    return pd.DataFrame(out)


def placebo(df: pd.DataFrame, col_of: dict, rng) -> dict:
    p = premiums(df, col_of)
    if p.empty:
        return {}
    ctry = p.groupby("iso3").premium.mean()
    n = len(ctry)
    m, sd = ctry.mean(), ctry.std(ddof=1)
    t = m / (sd / math.sqrt(n)) if sd > 0 else float("nan")
    # permutation: reassign coloniser labels across the same countries
    # P[i, k]: country i's mean premium if its coloniser were FOCUS[k] (decades with all four colonisers present)
    w = df.pivot_table(index=["iso3", "decade"], columns="model", values="sim")[FOCUS].dropna()
    isos = sorted(ctry.index)
    P = np.zeros((len(isos), 4))
    for a, i in enumerate(isos):
        s = w.loc[i].to_numpy()  # decades x 4
        for k in range(4):
            P[a, k] = float((s[:, k] - np.delete(s, k, axis=1).mean(axis=1)).mean())
    lab = np.array([FOCUS.index(col_of[i]) for i in isos])
    obs = P[np.arange(len(isos)), lab].mean()
    perms = np.array([rng.permutation(lab) for _ in range(N_PERM)])
    null = P[np.arange(len(isos))[None, :], perms].mean(axis=1)
    p_perm = (1 + np.sum(null >= obs - 1e-12)) / (1 + N_PERM)
    return {"countries": n, "country_decades": len(p), "mean_premium": m, "median_premium": float(ctry.median()),
            "share_countries_positive": float((ctry > 0).mean()), "t": t, "perm_null_mean": float(null.mean()),
            "perm_p_one_sided": float(p_perm), "own_is_closest_of_four": float((p.rank_own == 1).mean()),
            "_premiums": p}


def centred(df: pd.DataFrame, col_of: dict, rng) -> tuple[float, float, int]:
    """Coloniser-centred premium: how much more a country resembles its own former coloniser than the ex-colonies of
    the OTHER colonisers resemble that same coloniser in the same decade. Removes the fact that some colonisers look
    like everyone more than others do. Returns (mean over countries, one-sided permutation p, countries)."""
    w = df[df.model.isin(FOCUS)].pivot_table(index=["iso3", "decade"], columns="model", values="sim")
    isos = sorted(i for i in w.index.get_level_values(0).unique() if col_of.get(i) in FOCUS)
    if len(isos) < 4:
        return float("nan"), float("nan"), len(isos)
    S = np.full((len(isos), len(DECADES), 4), np.nan)
    for a, i in enumerate(isos):
        sub = w.loc[i]
        for dec, row in sub.iterrows():
            S[a, DECADES.index(dec)] = [row.get(m, np.nan) for m in FOCUS]
    have = ~np.isnan(S)
    Sz = np.nan_to_num(S)

    def stat(lab):
        own = np.eye(4, dtype=bool)[lab]                     # n x 4
        other = ~own[:, None, :] & have                      # n x D x 4: rows from ex-colonies of another coloniser
        M = (Sz * other).sum(0) / np.maximum(other.sum(0), 1)  # D x 4
        M[other.sum(0) == 0] = np.nan
        mine = S[np.arange(len(lab)), :, lab]                # n x D
        ref = M[:, lab].T                                    # n x D
        gap = mine - ref
        return float(np.nanmean(np.nanmean(gap, axis=1)))

    lab = np.array([FOCUS.index(col_of[i]) for i in isos])
    obs = stat(lab)
    null = np.array([stat(rng.permutation(lab)) for _ in range(N_PERM)])
    return obs, float((1 + np.sum(null >= obs - 1e-12)) / (1 + N_PERM)), len(isos)


def dim_premium(df, col_of):
    """Which dimensions carry the premium: mean own-minus-others gap per dimension."""
    out = {}
    for c in [c for c in df.columns if c.startswith("d_")]:
        sub = df[["iso3", "decade", "model", c]].dropna().rename(columns={c: "sim"})
        p = premiums(sub, col_of)
        if not p.empty:
            out[c[2:]] = (round(p.groupby("iso3").premium.mean().mean(), 3), p.iso3.nunique())
    return out


def key_findings(res: pd.DataFrame, cd: dict, sample: pd.DataFrame) -> list[str]:
    r = res.set_index("spec")
    g = lambda s, k: float(r.loc[s, k])
    c = lambda s, dim: cd[s][dim]
    P = lambda x: "p < 0.001" if x < 0.001 else f"p = {x:.3f}"
    return [
        f"1. **Removing the currency dimension does not change the result.** The coloniser-centred premium is {g('A2', 'centred_premium'):.3f} "
        f"with currency and {g('A3', 'centred_premium'):.3f} without it in the 21 hand-coded countries, and {g('B1', 'centred_premium'):.3f} "
        f"against {g('B2', 'centred_premium'):.3f} in the {int(g('B1', 'countries'))}-country external-data sample. Currency ties are real "
        f"(anchor premium {c('B1', 'anchor')[0]:+.3f}) but are not what drives the overall score.",
        f"2. **The premium is carried by legal origin.** On its own, legal origin gives a coloniser-centred premium of {c('B2', 'legal_origin')[0]:+.3f} "
        f"(full sample) and {c('A3', 'legal_origin')[0]:+.3f} (hand-coded). Remove it and the premium falls to {g('A5', 'centred_premium'):.3f} "
        f"(hand-coded, {P(g('A5', 'centred_p'))}) and {g('B3', 'centred_premium'):.3f} (full sample, {P(g('B3', 'centred_p'))}): "
        "detectable, but small on a 0-1 scale.",
        f"3. **Economic policy shows no inheritance.** Planning regime (hand-coded) {c('A3', 'planning_regime')[0]:+.3f} (p = {c('A3', 'planning_regime')[1]:.2f}); "
        f"state ownership (V-Dem, full sample) {c('B2', 'state')[0]:+.3f} (p = {c('B2', 'state')[1]:.2f}). Ex-colonies do not resemble their own "
        "coloniser's level of state control more than other colonisers' ex-colonies do.",
        f"4. **Planning institutions look inherited only against the coloniser frozen at independence.** Against static profiles the "
        f"institution premium is {c('A3', 'planning_institution')[0]:+.3f}; against profiles that change by decade it falls to "
        f"{c('A4', 'planning_institution')[0]:+.3f} (p = {c('A4', 'planning_institution')[1]:.3f}). Former French colonies kept plan ministries after "
        "France itself stopped planning: inheritance of a model the coloniser later abandoned.",
        f"5. **UN voting shows a small own-coloniser alignment** ({c('B2', 'un')[0]:+.3f} in agreement share, {P(c('B2', 'un')[1])}). "
        "It is dwarfed by the bloc pattern: from the 1980s ex-colonies vote with the USSR/Russia far more often than with the US "
        "(`similarity_B3.csv`, column d_un).",
        f"6. **The 21 hand-coded countries are representative on these measures:** A-spec and B-spec premiums are of the same size. "
        f"Sample: {len(sample)} ex-colonies sovereign after 1900; V-Dem omits {int(g('B2', 'countries') - g('B3', 'countries'))} small island "
        "states, so state-ownership results cover fewer countries.",
    ]


def fmt(x, nd=3):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    sample, dropped = build_sample()
    un, vd, irr, leg = load()
    a_specs, a_cols = tier_a(sample, un)
    b_specs = tier_b(sample, un, vd, irr, leg)
    col_all = dict(zip(sample.iso3, sample.coloniser))
    grp = dict(zip(sample.iso3, sample.group))
    sample.to_csv(OUT / "sample.csv", index=False)
    pd.DataFrame(dropped, columns=["iso3", "reason"]).to_csv(OUT / "excluded.csv", index=False)

    results, dims, prem_tables, cdims = [], {}, {}, {}
    runs = [(k, v, a_cols, "21 hand-coded") for k, v in a_specs.items()]
    for k, v in b_specs.items():
        runs.append((k, v, {i: c for i, c in col_all.items() if grp[i] == "core"}, "core ex-colonies"))
        runs.append((k + "+", v, {i: c for i, c in col_all.items() if grp[i] in ("core", "dominion", "via_dominion", "occupation_only", "late")}, "all incl. dominions, mandates via dominions, occupations"))
    for name, df, cols, label in runs:
        df = df[df.iso3.isin(cols)]
        df.to_csv(OUT / f"similarity_{name}.csv", index=False)
        res = placebo(df, cols, rng)
        if not res:
            continue
        prem_tables[name] = res.pop("_premiums")
        res["excess_over_null"] = res["mean_premium"] - res["perm_null_mean"]
        res["centred_premium"], res["centred_p"], _ = centred(df, cols, rng)
        cdims[name] = {}
        for c in [c for c in df.columns if c.startswith("d_")]:
            sub = df[["iso3", "decade", "model", c]].dropna().rename(columns={c: "sim"})
            cdims[name][c[2:]] = centred(sub, cols, rng)
        prem_tables[name].to_csv(OUT / f"premium_{name}.csv", index=False)
        dims[name] = dim_premium(df, cols)
        results.append({"spec": name, "sample": label, **res})
    res = pd.DataFrame(results)
    res.to_csv(OUT / "placebo_summary.csv", index=False)

    # premium by decade and by coloniser for the main specs
    by_dec = {n: prem_tables[n].groupby("decade").premium.mean() for n in prem_tables}
    by_col = {n: prem_tables[n].groupby("coloniser").agg(n=("iso3", "nunique"), premium=("premium", "mean")) for n in prem_tables}

    # liberalisation check: similarity to own coloniser vs to the US model, by decade (B3, core)
    lib = prem_tables["B3"].groupby("decade")[["own", "others", "usa", "sun"]].mean()

    # ---------------------------------------------------------------- report
    L = ["# Robustness report: currency, wrong coloniser, full sample", "",
         f"Generated {date.today().isoformat()} by `pipeline/analyse_systems.py`. Descriptive only.", "",
         "**Premium** = similarity to the country's own former coloniser minus its mean similarity to the other three colonisers "
         "(Britain, France, Portugal, the Netherlands), averaged over decades per country. Zero means the own coloniser is no "
         "more similar than a randomly chosen other coloniser. The permutation test reshuffles coloniser labels across the "
         f"same countries {N_PERM:,} times; p is the share of reshuffles with a premium at least as large as observed.", "",
         "## Key findings", ""] + key_findings(res, cdims, sample) + ["", "## Sample", "",
         f"- Ex-colonies sovereign after 1900: **{len(sample)}** "
         f"({', '.join(f'{k} {v}' for k, v in sample.group.value_counts().items())}).",
         f"- By former coloniser: {', '.join(f'{k} {v}' for k, v in sample.coloniser.value_counts().items())}.",
         "- Groups: *core* = colonies, protectorates and mandates of the four; *dominion* = Canada, Australia, New Zealand, South Africa, "
         "Ireland; *via_dominion* = territories the dominions held for the Crown (Papua New Guinea, Namibia, Samoa, Nauru); "
         "*occupation_only* = Italian colonies under British administration (Libya, Eritrea); *mixed* = Somalia, Vanuatu "
         "(excluded from the placebo); *late* = Timor-Leste.",
         f"- Excluded holdings: {len(dropped)} (still dependent, absorbed into other states, independent before 1900, or no rule by the four); "
         "list in `data/processed/robustness/excluded.csv`.", "",
         "## Results", "",
         "| spec | sample | countries | raw premium | reshuffled labels (null mean) | excess over null | permutation p | coloniser-centred premium | its p | own coloniser closest of the four |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.spec} | {r.sample} | {r.countries} | {fmt(r.mean_premium)} | {fmt(r.perm_null_mean)} | **{fmt(r.excess_over_null)}** | {fmt(r.perm_p_one_sided, 4)} | "
                 f"**{fmt(r.centred_premium)}** | {fmt(r.centred_p, 4)} | {r.own_is_closest_of_four:.0%} |")
    L += ["", "Specs: A1 as published; A2 after the coding check; A3 = A2 without currency; A4 = A3 with coloniser profiles that change by "
          "decade; A5 = A4 without legal origin. B1 = full-sample external measures (V-Dem state ownership, IRR currency anchor, La Porta "
          "legal origin, UN voting); B2 = B1 without currency; B3 = B2 without legal origin. '+' adds dominions, mandates held via "
          "dominions, occupations and Timor-Leste to the core sample.", "",
          "## Which dimensions carry the premium", "", "Mean own-minus-others gap per dimension (countries in brackets).", "",
          "| spec | " + " | ".join(["planning_regime", "planning_institution", "monetary_arrangement", "anchor", "state", "legal_origin", "un"]) + " |",
          "|---|---|---|---|---|---|---|---|"]
    for name, dd in dims.items():
        cells = [f"{dd[k][0]:+.3f} ({dd[k][1]})" if k in dd else "" for k in ["planning_regime", "planning_institution", "monetary_arrangement", "anchor", "state", "legal_origin", "un"]]
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "### Coloniser-centred premium by dimension (permutation p in brackets)", "",
          "How much more a country resembles its own former coloniser on one dimension than other colonisers' ex-colonies resemble that coloniser, same decade.", "",
          "| spec | " + " | ".join(["planning_regime", "planning_institution", "monetary_arrangement", "anchor", "state", "legal_origin", "un"]) + " |",
          "|---|---|---|---|---|---|---|---|"]
    for name, dd in cdims.items():
        cells = [f"{dd[k][0]:+.3f} ({dd[k][1]:.3f})" if k in dd and dd[k][0] == dd[k][0] else "" for k in ["planning_regime", "planning_institution", "monetary_arrangement", "anchor", "state", "legal_origin", "un"]]
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    L += ["", "## Premium by decade", "", "| spec | " + " | ".join(DECADES) + " |", "|---|" + "---|" * len(DECADES)]
    for n, s in by_dec.items():
        L.append(f"| {n} | " + " | ".join(fmt(s.get(d), 3) for d in DECADES) + " |")
    L += ["", "## Premium by former coloniser", "", "| spec | " + " | ".join(FOCUS) + " |", "|---|---|---|---|---|"]
    for n, t in by_col.items():
        L.append(f"| {n} | " + " | ".join(f"{t.loc[c, 'premium']:+.3f} ({int(t.loc[c, 'n'])})" if c in t.index else "" for c in FOCUS) + " |")
    L += ["", "## Own coloniser, other colonisers, US and Soviet/Russian models by decade (B3, core sample)", "",
          "Mean similarity on state ownership and UN voting.", "", "| decade | own coloniser | other three | US | USSR/Russia |", "|---|---|---|---|---|"]
    for d, r in lib.iterrows():
        L.append(f"| {d} | {r.own:.3f} | {r.others:.3f} | {r.usa:.3f} | {r.sun:.3f} |")
    (ROOT / "data/processed/robustness_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
