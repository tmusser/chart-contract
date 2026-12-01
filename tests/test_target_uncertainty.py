from __future__ import annotations

import pandas as pd
import pytest

from chart_contract import Chart, audit_spec

RULE = "claim.metric.target_uncertainty"


def _chart(lower, estimate, upper, *, operator="at_least", tolerance=0.0, **overrides):
    kwargs = {
        "data": pd.DataFrame({
            "period": ["before", "after"],
            "estimate": [0.8, estimate],
            "lower": [0.7, lower],
            "upper": [0.9, upper],
        }),
        "x": "period",
        "y": "estimate",
        "claim": "Observed estimate is compared with the target.",
        "source": "synthetic.target_uncertainty",
        "unit": "score",
        "title": "Estimate and target",
        "metric_target": 0.8,
        "target_operator": operator,
        "target_tolerance": tolerance,
        "target_selector_field": "period",
        "target_selector_value": "after",
        "interval_lower_field": "lower",
        "interval_upper_field": "upper",
        "interval_kind": "confidence",
        "interval_level": 0.95,
        "interval_method": "wald",
    }
    kwargs.update(overrides)
    return Chart.trend(**kwargs)


def _findings(report):
    return [f for f in report.findings if f.rule_id == RULE]


@pytest.mark.parametrize(
    "operator,tolerance,lower,estimate,upper,warn",
    [
        ("at_least", 0.0, 0.77, 0.81, 0.85, True),
        ("at_least", 0.0, 0.8, 0.81, 0.85, False),
        ("at_least", 0.0, 0.77, 0.79, 0.85, False),
        ("at_least", 0.0, 0.77, 0.8, 0.85, True),
        ("at_least", 0.05, 0.76, 0.81, 0.85, False),
        ("at_most", 0.0, 0.75, 0.79, 0.83, True),
        ("at_most", 0.0, 0.75, 0.79, 0.8, False),
        ("at_most", 0.05, 0.75, 0.79, 0.83, False),
        ("equal", 0.05, 0.76, 0.8, 0.84, False),
        ("equal", 0.05, 0.74, 0.8, 0.84, True),
        ("equal", 0.05, 0.76, 0.8, 0.86, True),
        ("equal", 0.0, 0.8, 0.8, 0.8, False),
        ("equal", 0.0, 0.79, 0.8, 0.81, True),
    ],
)
def test_target_uncertainty_chart_and_spec(operator, tolerance, lower, estimate, upper, warn):
    chart = _chart(lower, estimate, upper, operator=operator, tolerance=tolerance)
    for report in (
        chart.audit(),
        audit_spec(chart.to_vega_lite(), data=chart.data, claim=chart.claim),
    ):
        findings = _findings(report)
        assert len(findings) == int(warn)
        if warn:
            assert findings[0].severity == "WARN"
            assert "includes values that do not meet the target" in findings[0].message


def test_explicit_attainment_remains_true_but_reviewed():
    chart = _chart(0.77, 0.81, 0.85, claim="Conversion met target.")
    report = chart.audit()
    assert next(f for f in report.findings if f.rule_id == "claim.metric.target_semantics").severity == "PASS"
    assert _findings(report)[0].severity == "WARN"
    assert report.verdict == "REVIEW"


def test_invalid_bounds_do_not_emit_secondary_warning():
    chart = _chart(0.82, 0.81, 0.85)
    report = chart.audit()
    assert not _findings(report)
    assert next(f for f in report.findings if f.rule_id == "data.uncertainty.bounds").severity == "FAIL"


def test_missing_interval_contract_does_not_warn():
    chart = _chart(0.77, 0.81, 0.85)
    spec = chart.to_vega_lite()
    del spec["usermeta"]["uncertainty_contract"]
    assert not _findings(audit_spec(spec, data=chart.data, claim=chart.claim))


def test_stale_target_receipt_does_not_emit_secondary_warning():
    chart = _chart(0.77, 0.81, 0.85)
    spec = chart.to_vega_lite()
    spec["usermeta"]["target_contract"]["observed_value"] = 0.82
    report = audit_spec(spec, data=chart.data, claim=chart.claim)
    assert not _findings(report)
    assert next(f for f in report.findings if f.rule_id == "data.metric.target_observation").severity == "FAIL"
