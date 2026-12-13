import logging

import pandas as pd
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.datasets import DATASETS
from app.errors import DataValidationError
from app.models import MODELS, ProductPart

log = logging.getLogger(__name__)
MAX_ERRORS = 20


def _parse_dates(series: pd.Series, formats: str | list[str]) -> pd.Series:
    fmt_list = [formats] if isinstance(formats, str) else list(formats)
    result = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    for fmt in fmt_list:
        remaining = series.notna() & result.isna()
        if not remaining.any():
            break
        parsed = pd.to_datetime(series[remaining], format=fmt, errors="coerce")
        result.loc[remaining] = parsed
    return result


def clean(dataset: str, df: pd.DataFrame):
    """Rename columns to DB names and parse numeric and date/datetime fields."""
    spec = DATASETS[dataset]
    df = df.rename(columns=spec["columns"]).copy()
    errors = []

    for col in spec["ints"] + spec["floats"]:
        num = pd.to_numeric(df[col], errors="coerce")
        for i in df.index[df[col].notna() & num.isna()]:
            errors.append(f"Row {i + 2}: {col} is not a valid number ('{df.at[i, col]}')")
        df[col] = num

    for col, fmt in {**spec["dates"], **spec["datetimes"]}.items():
        parsed = _parse_dates(df[col], fmt)
        expected_fmt = fmt if isinstance(fmt, str) else " or ".join(fmt)
        for i in df.index[df[col].notna() & parsed.isna()]:
            errors.append(f"Row {i + 2}: {col} has an invalid date ('{df.at[i, col]}', expected {expected_fmt})")
        df[col] = parsed
    return df, errors


def validate(dataset: str, df: pd.DataFrame, db: Session) -> list[str]:
    spec = DATASETS[dataset]
    key = spec["key"]
    errors = []

    for i in df.index[df[key].isna()]:
        errors.append(f"Row {i + 2}: {key} is empty")
    for i in df.index[df[key].notna() & df[key].duplicated(keep=False)]:
        errors.append(f"Row {i + 2}: duplicate {key} '{df.at[i, key]}' in CSV")

    for col in spec["min_zero"]:
        for i in df.index[df[col] < 0]:
            errors.append(f"Row {i + 2}: {col} cannot be negative ({df.at[i, col]})")

    for first, second in spec["date_order"]:
        for i in df.index[df[first] > df[second]]:
            errors.append(f"Row {i + 2}: {first} cannot be after {second}")

    for col, other_dataset, other_col in spec["fks"]:
        model = MODELS[other_dataset]
        known = {v for (v,) in db.execute(select(getattr(model, other_col)))}
        for i in df.index[df[col].notna() & ~df[col].isin(known)]:
            errors.append(
                f"Row {i + 2}: {col} '{df.at[i, col]}' was not found in {other_dataset} "
                f"(load {other_dataset} first)"
            )

    if dataset == "products":
        for i in df.index[df["bom_part_numbers"].isna()]:
            errors.append(f"Row {i + 2}: bom_part_numbers is empty")
    return errors


def _py(value, col, spec):
    """Convert pandas value to native Python type (None, int, float, date, datetime)."""
    if value is None or value is pd.NA or (not isinstance(value, str) and pd.isna(value)):
        return None
    if col in spec["ints"]:
        return int(value)
    if col in spec["floats"]:
        return float(value)
    if col in spec["dates"]:
        return value.date()
    if col in spec["datetimes"]:
        return value.to_pydatetime()
    return value


def load_dataset(db: Session, dataset: str, raw_df: pd.DataFrame, dry_run: bool = False) -> dict:
    spec = DATASETS[dataset]
    df, errors = clean(dataset, raw_df)
    if not errors:
        errors = validate(dataset, df, db)
    if errors:
        log.warning("%s: found %d validation error(s)", dataset, len(errors))
        raise DataValidationError(errors[:MAX_ERRORS])

    model = MODELS[dataset]
    model_cols = {c.name for c in model.__table__.columns}
    records = [
        {col: _py(row[col], col, spec) for col in df.columns}
        for _, row in df.iterrows()
    ]

    key = spec["key"]
    existing = {v for (v,) in db.execute(select(getattr(model, key)))}
    inserted = sum(1 for r in records if r[key] not in existing)
    summary = {
        "dataset": dataset,
        "rows": len(records),
        "inserted": inserted,
        "updated": len(records) - inserted,
        "dry_run": dry_run,
    }
    if dry_run:
        return summary

    try:
        for rec in records:
            db.merge(model(**{k: v for k, v in rec.items() if k in model_cols}))
        db.flush()
        if dataset == "products":
            _replace_parts(db, records)
        db.commit()
    except Exception:
        db.rollback()
        log.exception("Failed to load %s; transaction rolled back", dataset)
        raise
    log.info("Loaded %s: %s", dataset, summary)
    return summary


def _replace_parts(db: Session, records: list[dict]):
    skus = [r["sku"] for r in records]
    db.execute(delete(ProductPart).where(ProductPart.sku.in_(skus)))
    for rec in records:
        parts = {p.strip() for p in rec["bom_part_numbers"].split("|") if p.strip()}
        for part in sorted(parts):
            db.add(ProductPart(sku=rec["sku"], part_number=part))