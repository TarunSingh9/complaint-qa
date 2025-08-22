# src/ingest/load_excel.py
from __future__ import annotations
import re
import pandas as pd
from pathlib import Path

from src.config import Settings
from src.db import fetch_all, exec_many
from src.utils.text_clean import normalize_text

# We require these 3; Plant code is optional (we can derive it)
REQUIRED = ["Plant name", "Issue", "Comment"]

# normalized synonyms -> canonical
SYNONYMS = {
    "plant name": "Plant name",
    "plant": "Plant name",
    "plantname": "Plant name",
    "plant_name": "Plant name",

    "issue": "Issue",
    "problem": "Issue",
    "issue description": "Issue",

    "comment": "Comment",
    "comments": "Comment",
    "remark": "Comment",
    "remarks": "Comment",

    # optional plant code
    "plant code": "Plant code",
    "plantcode": "Plant code",
    "plant_code": "Plant code",
    "code": "Plant code",
}

def _norm(s: str) -> str:
    s = str(s).replace("\u00A0", " ")  # non-breaking space
    s = re.sub(r"\s+", " ", s.strip().lower())
    return s

def _read_raw(path: str | Path, sheet=0, header_row: int | None = None):
    if header_row is None:
        return pd.read_excel(path, sheet_name=sheet, header=None, dtype=str, engine="openpyxl")
    return pd.read_excel(path, sheet_name=sheet, header=header_row, dtype=str, engine="openpyxl")

def _coerce_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for c in df.columns:
        nc = _norm(c)
        if nc in SYNONYMS:
            rename[c] = SYNONYMS[nc]
    if rename:
        df = df.rename(columns=rename)
    return df

def _promote_row_to_header(df: pd.DataFrame, row_idx: int) -> pd.DataFrame:
    new_cols = [str(x).strip() for x in df.iloc[row_idx].tolist()]
    df = df.drop(index=list(range(row_idx + 1))).reset_index(drop=True)
    df.columns = new_cols
    return df

def _load_with_flexible_header(path: str | Path, sheet=0) -> pd.DataFrame:
    # try header at top
    df0 = _read_raw(path, sheet, header_row=0)
    df0.columns = [str(c).strip() for c in df0.columns]
    df0 = _coerce_columns(df0)
    if any(col in df0.columns for col in ["Plant name", "Issue", "Comment"]):
        return df0

    # scan first 10 rows to guess header
    raw = _read_raw(path, sheet, header_row=None).fillna("")
    for i in range(min(10, len(raw))):
        cand = _promote_row_to_header(raw.copy(), i)
        cand.columns = [str(c).strip() for c in cand.columns]
        cand = _coerce_columns(cand)
        if all(col in cand.columns for col in ["Plant name", "Issue", "Comment"]):
            return cand

    # fallback (will be validated later)
    return df0

def _code_from_name(name: str) -> str:
    if not isinstance(name, str):
        name = str(name or "")
    base = re.sub(r"[^A-Za-z0-9]+", "", name).upper()
    return base or "UNKNOWN"

def _to_scalar(v) -> str:
    """Coerce a pandas Series/array-like into a single string value."""
    import pandas as _pd
    if isinstance(v, _pd.Series):
        v = v.dropna()
        if len(v) == 0:
            return ""
        v = v.iloc[0]
    return "" if v is None else str(v)

def run(path: str | Path | None = None, sheet: int | str = 0) -> None:
    # Resolve Excel path
    excel_path = Path(path or Settings.EXCEL_PATH)
    if not excel_path.is_file():
        raise FileNotFoundError(f"Excel not found: {excel_path}")

    # Load + normalize headers
    df = _load_with_flexible_header(excel_path, sheet=sheet)
    df.columns = [str(c).strip() for c in df.columns]
    df = _coerce_columns(df)

    # NEW: drop duplicate columns after renaming/synonyms (keep first)
    df = df.loc[:, ~pd.Index(df.columns).duplicated(keep="first")]

    # Validate required columns
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing columns after normalization: {missing}\n"
            f"Detected columns: {list(df.columns)}\n"
            f"Expect at least: {REQUIRED} (Plant code optional)"
        )

    # Keep only what we need (+ optional Plant code)
    keep = [c for c in ["Plant name", "Plant code", "Issue", "Comment"] if c in df.columns]
    df = df[keep].copy()

    # Derive Plant code if missing
    if "Plant code" not in df.columns:
        df["Plant code"] = df["Plant name"].map(_code_from_name)

    # Clean content
    df = df.fillna({"Comment": ""})
    df["Issue"] = df["Issue"].astype(str).map(normalize_text)
    df["Comment"] = df["Comment"].astype(str).map(normalize_text)
    df["Plant name"] = df["Plant name"].astype(str).str.strip()
    df["Plant code"] = df["Plant code"].astype(str).str.strip()

    # Upsert plants
    plant_rows = {( _to_scalar(r["Plant code"]), _to_scalar(r["Plant name"]) ) for _, r in df.iterrows()}
    if plant_rows:
        exec_many(
            "INSERT IGNORE INTO plants(plant_code, plant_name) VALUES(%s,%s)",
            [(pc, pn) for (pc, pn) in plant_rows]
        )

    # Map plant_code -> id
    plant_map = {p["plant_code"]: p["id"] for p in fetch_all("SELECT id, plant_code FROM plants")}

    # Prepare complaints
    complaint_rows, missing_pid = [], []
    for _, r in df.iterrows():
        pc = _to_scalar(r["Plant code"])         # NEW: coerce to scalar
        pid = plant_map.get(pc)
        if pid is None:
            missing_pid.append(pc)
            continue
        issue = _to_scalar(r["Issue"])           # NEW: coerce to scalar
        comment = _to_scalar(r["Comment"])       # NEW: coerce to scalar
        complaint_rows.append((pid, issue, comment))

    if missing_pid:
        uniq = sorted(set(missing_pid))
        raise ValueError(f"Plant codes not found after upsert: {uniq[:15]}{'...' if len(uniq)>15 else ''}")

    if complaint_rows:
        exec_many(
            "INSERT INTO complaints(plant_id, issue, comment) VALUES(%s,%s,%s)",
            complaint_rows
        )

if __name__ == "__main__":
    run()
