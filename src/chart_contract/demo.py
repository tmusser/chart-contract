"""Three views of the same synthetic order counts, audited on demand."""

import json
from pathlib import Path

from .spec_policy import audit_spec


def run_demo(format_name: str, export: Path | None) -> str:
    claim = "East recorded five more orders than West."
    cases = []
    for name, explanation in (
        ("cropped", "Starting at 95 makes a 5% gap look like a 2x difference."),
        ("zero", "Restore zero. The title 'Chart' still hides the comparison."),
        ("clear", "Use the observed difference as the title."),
    ):
        scale = {"zero": False, "domain": [95, 110]} if name == "cropped" else {"zero": True}
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "title": {"text": claim if name == "clear" else "Chart", "subtitle": "Source: synthetic.orders"},
            "usermeta": {"claim": claim, "source": "synthetic.orders", "unit": "orders"},
            "data": {"values": [{"region": "East", "orders": 105}, {"region": "West", "orders": 100}]},
            "mark": "bar",
            "encoding": {
                "x": {"field": "orders", "type": "quantitative", "scale": scale},
                "y": {"field": "region", "type": "nominal"},
            },
        }
        report = audit_spec(spec=spec)
        cases.append((name, explanation, spec, report))

    if export:
        export.mkdir()
        for name, _, spec, _ in cases:
            with (export / f"{name}.vl.json").open("x", encoding="utf-8") as stream:
                json.dump(spec, stream, indent=2)
                stream.write("\n")

    if format_name == "json":
        return json.dumps([
            {"name": name, "explanation": explanation, "spec": spec, "report": report.to_dict()}
            for name, explanation, spec, report in cases
        ], indent=2)

    md = format_name == "markdown"
    lines = [("# " if md else "") + "Same orders, three charts", "",
             "Synthetic data | East 105 | West 100", claim]
    for name, explanation, _, report in cases:
        lines.extend(["", ("## " if md else "") + f"{report.verdict} | {name}", "", explanation, ""])
        for finding in report.findings:
            if finding.severity != "PASS":
                lines.append(f"- {finding.rule_id}: {finding.message}")
    lines.append("READY means the audit checks passed. The source counts still need verification.")
    if not export:
        lines.extend(["", "Try it yourself: chart-contract demo --export charts"])
    return "\n".join(lines)
