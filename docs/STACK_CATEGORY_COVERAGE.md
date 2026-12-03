# Normalized stack category-coverage contract

A 100% stack may still sum to 100% after an upstream channel disappears. The opt-in `data.stack.category_coverage` rule checks the **supplied source inventory**, not percentage arithmetic.

The current v1 contract supports external Vega-Lite `bar` and `area` specs with an explicit `x.stack: "normalize"` or `y.stack: "normalize"`. It requires the declared period and numeric value on positional axes and the category on `color`. It does **not** run Vega-Lite transforms, interpret rendered output, or create missing observations.

## Example

```python
from chart_contract import audit_spec

spec = {
    "mark": "bar",
    "encoding": {
        "x": {"field": "month", "type": "ordinal"},
        "y": {"field": "value", "type": "quantitative", "stack": "normalize"},
        "color": {"field": "channel", "type": "nominal"},
    },
    "usermeta": {
        "claim": "Marketing channel shares by month.",
        "source": "warehouse.marketing_channels",
        "unit": "share",
        "stack_category_coverage": {
            "version": 1,
            "period_field": "month",
            "category_field": "channel",
            "value_field": "value",
            "status_field": "observation_state",  # optional
            "inventory": [
                {"period": "Jan", "categories": ["Paid", "Organic", "Referral"]},
                {"period": "Feb", "categories": ["Paid", "Organic", "Referral"]},
            ],
        },
    },
}
report = audit_spec(spec, data=source_dataframe)
```

The full expected grid is explicit, **per reporting period**. If February/Referral disappears, the rule fails even if Paid + Organic still render as a normalized 100% total. A source row labeled `structural_zero` with a numeric zero counts as present. A row labeled `missing` or `suppressed` does not count as covered, and these values must be null. An unannotated numeric zero is considered reported numeric evidence, **not proof of structural-zero semantics**.

If `status_field` is omitted, all cells must have finite numeric values. If supplied, supported statuses are `observed`, `structural_zero`, `missing`, and `suppressed`. Unsupported states, contradictions, duplicate period/category rows, undeclared extra rows, malformed inventory entries, absent source evidence, and incompatible stack encodings fail closed.

V1 deliberately does not infer expected categories from observed data, infer zero from absence, aggregate duplicate keys, regenerate normalized shares, or claim upstream taxonomy correctness. This covers external specs through `audit_spec`; first-party Chart builders do not currently expose normalized stacked chart intents. The contract is entirely opt-in and has no effect on specs that omit the metadata.
