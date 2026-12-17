"""Download and condense the open sources used by the development-systems layer into data/raw/.

  UN General Assembly agreement scores  Bailey, Strezhnev & Voeten, Harvard Dataverse doi:10.7910/DVN/LEJUQZ (CC0)
  Penn World Table 11.0                 Feenstra, Inklaar & Timmer, dataverse.nl doi:10.34894/FABVLR (CC BY 4.0)
  CEPII Gravity V202211                 Conte, Cotterlaz & Mayer (2022), legal origins from La Porta et al. (2008) (Etalab 2.0)
  V-Dem country-year                    Coppedge et al., via github.com/vdeminstitute/vdemdata (CC BY-SA 4.0)
  Ilzetzki, Reinhart & Rogoff (2019)   de facto exchange-rate regimes and anchors, Harvard Dataverse doi:10.7910/DVN/IDEXPY (CC0)

Raw downloads are large; only condensed parquet files are kept. Run: python pipeline/fetch_systems_sources.py   (needs pandas, pyarrow, pyreadr, openpyxl, pycountry)
"""
from __future__ import annotations

import io

import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data/raw"
UA = {"User-Agent": "afterempire-research/0.2"}
REFS = {200: "GBR", 220: "FRA", 235: "PRT", 210: "NLD", 365: "RUS", 2: "USA", 211: "BEL", 230: "ESP", 325: "ITA", 255: "DEU"}


def get(url: str, dest: Path) -> Path:
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    print("downloading", url)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    return dest


def unvotes():
    d = RAW / "unvotes"
    ag = get("https://dataverse.harvard.edu/api/access/datafile/11837234", d / "AgreementScores.csv")
    ip = get("https://dataverse.harvard.edu/api/access/datafile/10295878", d / "Idealpoints.csv")
    iso = pd.read_csv(ip, usecols=["ccode", "iso3c"]).dropna().drop_duplicates("ccode").set_index("ccode")["iso3c"]
    parts = []
    for ch in pd.read_csv(ag, usecols=["ccode1", "ccode2", "agree", "year"], chunksize=2_000_000):
        ch = ch[ch.ccode2.isin(REFS)]
        parts.append(ch)
    a = pd.concat(parts)
    a["iso3c"] = a.ccode1.map(iso)
    a["ref"] = a.ccode2.map(REFS)
    a = a.dropna(subset=["iso3c"])[["iso3c", "ref", "year", "agree"]]
    a.to_parquet(d / "agree_ref.parquet", index=False)
    print("unvotes", len(a))


def pwt():
    d = RAW / "pwt"
    f = get("https://dataverse.nl/api/access/datafile/554024", d / "pwt110_na_data.dta")
    p = pd.read_stata(f)
    p["open"] = (p.v_x.abs() + p.v_m.abs()) / p.v_gdp
    p["gov"] = p.v_g / p.v_gdp
    p[["countrycode", "year", "open", "gov"]].to_parquet(d / "pwt11_ratios.parquet", index=False)
    print("pwt", len(p))


def gravity_legal():
    d = RAW / "gravity"
    z = get("https://www.cepii.fr/DATA_DOWNLOAD/gravity/data/Gravity_csv_V202211.zip", d / "Gravity_csv_V202211.zip")
    with zipfile.ZipFile(z) as zf:
        name = next(n for n in zf.namelist() if n.lower().endswith(".csv") and "gravity" in n.lower())
        cols = ["year", "iso3_o", "legal_old_o", "legal_new_o"]
        rows = []
        with zf.open(name) as fh:
            for ch in pd.read_csv(fh, usecols=cols, chunksize=3_000_000):
                rows.append(ch.drop_duplicates(["year", "iso3_o"]))
    g = pd.concat(rows).drop_duplicates(["year", "iso3_o"])
    g = g.sort_values("year").groupby("iso3_o").agg(legal_old=("legal_old_o", lambda s: s.dropna().iloc[-1] if s.notna().any() else None),
                                                   legal_new=("legal_new_o", lambda s: s.dropna().iloc[-1] if s.notna().any() else None)).reset_index()
    g.to_csv(d / "legal_origin_laporta.csv", index=False)
    print("legal origins", len(g))


def vdem():
    """V-Dem country-year (CC BY-SA 4.0), via the institute's own R package repository on GitHub."""
    import pyreadr

    d = RAW / "vdem"
    f = get("https://raw.githubusercontent.com/vdeminstitute/vdemdata/master/data/vdem.RData", d / "vdem.RData")
    v = pyreadr.read_r(f)["vdem"]
    cols = ["country_text_id", "country_name", "year", "v2clstown", "v2clstown_osp", "v2clstown_osp_codelow", "v2clstown_osp_codehigh"]
    v[cols].to_parquet(d / "vdem_stown.parquet", index=False)
    print("vdem", len(v))


IRR_NAMES = {"Azerbaijan Rep. of": "AZE", "Bahrain Kingdom of": "BHR", "Bosnia & Herzegovina": "BIH", "Central  African Rep.": "CAF",
             "China, PR": "CHN", "Congo Dem. Rep. of": "COD", "Congo Rep. of": "COG", 'Cote D"Ivoire': "CIV", "Czech Rep.": "CZE",
             "El  Salvador": "SLV", "Guinea Bissau": "GNB", "Kyrgyz Rep.": "KGZ", "Lao  Dem. Rep.": "LAO", "Liechtesntein": "LIE",
             "Macedonia FYR": "MKD", "Marshall   Islands": "MHL", "Netherlands  Antilles": "ANT", "Sao Tome & Principe": "STP",
             "Serbia,  Rep. of": "SRB", "St Vincent & Grenadines": "VCT", "Syrian Arab Rep.": "SYR", "Trinidad Tobago": "TTO",
             "United  Kingdom": "GBR", "West Bank and Gaza": "PSE", "Yemen Rep. of": "YEM", "Korea": "KOR", "Curacao": "CUW"}


def irr():
    """Ilzetzki, Reinhart & Rogoff (2019) de facto exchange-rate regimes and anchor currencies, 1940-2016 (CC0),
    Harvard Dataverse doi:10.7910/DVN/IDEXPY."""
    import pycountry

    d = RAW / "irr"
    anc = get("https://dataverse.harvard.edu/api/access/datafile/3335948", d / "Anchor_annual.xlsx")
    era = get("https://dataverse.harvard.edu/api/access/datafile/3335947?format=original", d / "ERA_annual.xlsx")
    m = pd.read_excel(anc, "Master", header=None)
    by_name = dict(zip(m.iloc[7, 1:].astype(str).str.strip(), m.iloc[6, 1:]))
    a = m.iloc[11:, 1:]
    a.columns = m.iloc[6, 1:]
    a.index = m.iloc[11:, 0].astype(int)
    a = a.loc[:, [c for c in a.columns if isinstance(c, str)]]
    anchor = a.stack(future_stack=True).rename("anchor").reset_index()
    anchor.columns = ["year", "iso3", "anchor"]
    out = {}
    for sheet in ("Coarse", "Fine"):
        c = pd.read_excel(era, sheet, header=None)
        names = [" ".join(x for x in (p, q) if isinstance(x, str)).strip() for p, q in zip(c.iloc[4, 2:], c.iloc[5, 2:])]
        isos = []
        for n in names:
            i = IRR_NAMES.get(n) or by_name.get(n)
            if i is None:
                try:
                    i = pycountry.countries.search_fuzzy(n)[0].alpha_3
                except LookupError:
                    i = None
            isos.append(i)
        t = c.iloc[7:, 2:]
        t.columns = isos
        t.index = pd.to_numeric(c.iloc[7:, 1], errors="coerce")
        t = t[t.index.notna()]
        t.index = t.index.astype(int)
        t = t.loc[:, [x for x in t.columns if isinstance(x, str)]]
        t = t.loc[:, ~t.columns.duplicated()]
        s = t.stack(future_stack=True).rename(sheet.lower()).reset_index()
        s.columns = ["year", "iso3", sheet.lower()]
        s[sheet.lower()] = pd.to_numeric(s[sheet.lower()], errors="coerce")
        out[sheet] = s
    r = out["Coarse"].merge(out["Fine"], on=["year", "iso3"], how="outer").merge(anchor, on=["year", "iso3"], how="left")
    r.to_parquet(d / "irr.parquet", index=False)
    print("irr", len(r), r.iso3.nunique())


if __name__ == "__main__":
    unvotes()
    pwt()
    gravity_legal()
    vdem()
    irr()
