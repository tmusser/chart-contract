"""Opt-in category inventory audit for normalized stacked Vega-Lite charts.

This checks the *source* period/category grid, never the sum of visible percentages.
It does not impute missing rows or execute Vega-Lite transforms.
"""

from __future__ import annotations

from collections.abc import Mapping
from numbers import Real
from typing import Any

import pandas as pd

from .audit import FAIL, PASS, AuditReport

RULE = "data.stack.category_coverage"
STATES = {"observed", "structural_zero", "missing", "suppressed"}


def _field(encoding: Mapping[str, Any], channel: str) -> str | None:
    value = encoding.get(channel)
    return value.get("field") if isinstance(value, Mapping) and isinstance(value.get("field"), str) else None


def _stacked(encoding: Mapping[str, Any]) -> bool:
    return any(
        isinstance(encoding.get(channel), Mapping)
        and encoding[channel].get("stack") == "normalize"
        for channel in ("x", "y")
    )


def audit_stack_category_coverage(
    report: AuditReport, spec: Mapping[str, Any],
    analytical_spec: Mapping[str, Any], encoding: Any,
    frame: pd.DataFrame | None,
) -> None:
    meta = spec.get("usermeta")
    if not isinstance(meta, Mapping) or "stack_category_coverage" not in meta:
        return

    def fail(message: str) -> None:
        report.add(RULE, FAIL, message, field="usermeta.stack_category_coverage",
                   suggestion="Supply complete source rows or correct the declared period/category inventory; do not fill missing rows with zero.")

    cfg = meta["stack_category_coverage"]
    if not isinstance(cfg, Mapping) or set(cfg) - {"version", "period_field", "category_field", "value_field", "status_field", "inventory"}:
        fail("Category coverage must be a mapping with only supported v1 fields.")
        return
    if cfg.get("version") != 1 or isinstance(cfg.get("version"), bool):
        fail("Category coverage requires version 1.")
        return
    fields = [cfg.get(name) for name in ("period_field", "category_field", "value_field")]
    status_field = cfg.get("status_field")
    if any(not isinstance(v, str) or not v.strip() for v in fields) or len(set(fields)) != 3:
        fail("Period, category and value fields must be three distinct non-empty strings.")
        return
    if status_field is not None and (not isinstance(status_field, str) or not status_field.strip() or status_field in fields):
        fail("Optional status_field must be a distinct non-empty string.")
        return
    if not isinstance(encoding, Mapping) or not _stacked(encoding):
        fail("Category coverage requires a visibly normalized Vega-Lite stack (x.stack or y.stack = normalize).")
        return
    mark = analytical_spec.get("mark")
    mark_type = mark.get("type") if isinstance(mark, Mapping) else mark
    if mark_type not in {"bar", "area"}:
        fail("Category coverage v1 supports normalized bar or area stacks only.")
        return
    if (_field(encoding, "color") != fields[1]
            or _field(encoding, "x") != fields[0] and _field(encoding, "y") != fields[0]
            or _field(encoding, "x") != fields[2] and _field(encoding, "y") != fields[2]):
        fail("Declared period, category and value fields must bind visible position/color encodings.")
        return
    if analytical_spec.get("transform") or spec.get("transform"):
        fail("Category coverage cannot reconstruct transformed evidence in v1; audit pre-transform rows.")
        return
    inventory = cfg.get("inventory")
    if not isinstance(inventory, list) or not inventory:
        fail("Inventory must be a non-empty list of period/category entries.")
        return

    expected: dict[str, set[str]] = {}
    for entry in inventory:
        if not isinstance(entry, Mapping) or set(entry) != {"period", "categories"}:
            fail("Every inventory entry must have exactly period and categories.")
            return
        period, categories = entry["period"], entry["categories"]
        if not isinstance(period, str) or not period.strip() or period in expected:
            fail("Inventory period labels must be unique non-empty strings.")
            return
        if (not isinstance(categories, list) or not categories
                or any(not isinstance(c, str) or not c.strip() for c in categories)
                or len(categories) != len(set(categories))):
            fail("Each period requires a non-empty list of unique non-empty category labels.")
            return
        expected[period] = set(categories)

    if frame is None or any(name not in frame.columns for name in [*fields, *([status_field] if status_field else [])]):
        fail("Full source evidence and all declared fields are required.")
        return

    seen: set[tuple[str, str]] = set()
    for row in frame.to_dict("records"):
        period, category, value = (row[name] for name in fields)
        if not isinstance(period, str) or not isinstance(category, str) or not period.strip() or not category.strip():
            fail("Source period and category labels must be non-empty strings.")
            return
        pair = (period, category)
        if pair in seen:
            fail(f"Duplicate period/category source row: {period!r} / {category!r}.")
            return
        seen.add(pair)
        if period not in expected or category not in expected[period]:
            fail(f"Undeclared source period/category: {period!r} / {category!r}.")
            return
        if status_field:
            status = row[status_field]
            if status not in STATES:
                fail(f"Unsupported observation status for {period!r} / {category!r}.")
                return
            if status in {"missing", "suppressed"}:
                if not pd.isna(value):
                    fail(f"Unavailable {status} observation carries a value for {period!r} / {category!r}.")
                    return
                # Present but unavailable is not a covered category.
                continue
            if status == "structural_zero" and (isinstance(value, bool) or not isinstance(value, Real) or not pd.notna(value) or value != 0):
                fail(f"Structural zero requires numeric zero for {period!r} / {category!r}.")
                return
        if isinstance(value, bool) or not isinstance(value, Real) or not pd.notna(value) or not float("-inf") < float(value) < float("inf"):
            fail(f"Non-finite/non-numeric reported value for {period!r} / {category!r}.")
            return

    covered = set()
    for row in frame.to_dict("records"):
        if status_field and row[status_field] in {"missing", "suppressed"}:
            continue
        covered.add((row[fields[0]], row[fields[1]]))
    missing = sorted((p, c) for p, cats in expected.items() for c in cats if (p, c) not in covered)
    if missing:
        sample = ", ".join(f"{p}/{c}" for p, c in missing[:8])
        fail(f"Missing or unavailable categories in {len(missing)} expected period/category cells: {sample}.")
        return
    report.add(RULE, PASS, f"All {len(covered)} declared period/category cells have numeric evidence across {len(expected)} periods; explicit structural zeros count as present.")
