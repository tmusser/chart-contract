"""Regression coverage for opt-in 100% stack category inventory validation."""

from copy import deepcopy

import pandas as pd
import pytest

from chart_contract import audit_spec

RULE = "data.stack.category_coverage"


def fixture():
    periods = ["Jan", "Feb"]
    categories = ["Paid", "Organic", "Referral"]
    frame = pd.DataFrame([
        {"month": month, "channel": channel, "share": 0.0 if channel == "Referral" and month == "Feb" else 1.0,
         "state": "structural_zero" if channel == "Referral" and month == "Feb" else "observed"}
        for month in periods for channel in categories
    ])
    spec = {
        "mark": "bar",
        "encoding": {
            "x": {"field": "month", "type": "ordinal"},
            "y": {"field": "share", "type": "quantitative", "stack": "normalize"},
            "color": {"field": "channel", "type": "nominal"},
        },
        "usermeta": {
            "claim": "Marketing channel shares by month.",
            "source": "synthetic.channels",
            "unit": "share",
            "stack_category_coverage": {
                "version": 1,
                "period_field": "month",
                "category_field": "channel",
                "value_field": "share",
                "status_field": "state",
                "inventory": [{"period": period, "categories": categories} for period in periods],
            },
        },
    }
    return spec, frame


def coverage(spec, data):
    findings = [f for f in audit_spec(spec, data=data).findings if f.rule_id == RULE]
    assert len(findings) == 1
    return findings[0]


def test_complete_with_explicit_structural_zero_passes():
    spec, frame = fixture()
    assert coverage(spec, frame).severity == "PASS"


def test_omitted_category_fails_even_if_remaining_stack_normalizes():
    spec, frame = fixture()
    frame = frame.loc[~((frame.month == "Feb") & (frame.channel == "Referral"))]
    result = coverage(spec, frame)
    assert result.severity == "FAIL"
    assert "Feb/Referral" in result.message


def test_reported_numeric_zero_without_status_is_not_assumed_structural():
    spec, frame = fixture()
    del spec["usermeta"]["stack_category_coverage"]["status_field"]
    assert coverage(spec, frame.drop(columns=["state"])).severity == "PASS"


@pytest.mark.parametrize("state,value", [
    ("structural_zero", 0.1),
    ("missing", 0.0),
    ("suppressed", 0.0),
    ("missing", None),
    ("suppressed", None),
    ("invalid", None),
    ("observed", None),
])
def test_unavailable_or_contradictory_states_cannot_pass(state, value):
    spec, frame = fixture()
    frame["share"] = frame["share"].astype(object)
    frame.loc[(frame.month == "Feb") & (frame.channel == "Referral"), ["state", "share"]] = [state, value]
    assert coverage(spec, frame).severity == "FAIL"


def test_duplicate_period_category_fails():
    spec, frame = fixture()
    assert coverage(spec, pd.concat([frame, frame.iloc[[0]]])).severity == "FAIL"


def test_unexpected_category_or_period_fails():
    spec, frame = fixture()
    frame.loc[0, "channel"] = "Unknown"
    assert coverage(spec, frame).severity == "FAIL"


@pytest.mark.parametrize("mutation", [
    lambda s: s["encoding"]["y"].pop("stack"),
    lambda s: s["encoding"]["color"].update(field="other"),
    lambda s: s["usermeta"]["stack_category_coverage"].update(version=2),
    lambda s: s["usermeta"]["stack_category_coverage"]["inventory"].append(
        {"period": "Feb", "categories": ["Referral"]}),
    lambda s: s["usermeta"]["stack_category_coverage"].update(impute_missing=True),
    lambda s: s.update(transform=[{"filter": "datum.share >= 0"}]),
])
def test_bad_or_unverifiable_contract_fails(mutation):
    spec, frame = fixture()
    mutation(spec)
    assert coverage(spec, frame).severity == "FAIL"


def test_no_evidence_fails_closed():
    spec, _ = fixture()
    assert coverage(spec, None).severity == "FAIL"


def test_absent_opt_in_does_not_add_rule():
    spec, frame = fixture()
    del spec["usermeta"]["stack_category_coverage"]
    assert all(f.rule_id != RULE for f in audit_spec(spec, data=frame).findings)


def test_period_specific_inventory_allows_declared_taxonomy_change():
    spec, frame = fixture()
    spec["usermeta"]["stack_category_coverage"]["inventory"][0]["categories"] = ["Paid", "Organic"]
    frame = frame.loc[~((frame.month == "Jan") & (frame.channel == "Referral"))]
    assert coverage(spec, frame).severity == "PASS"
