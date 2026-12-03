"""Machine-readable audit profile metadata and semantic bindings."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from importlib.metadata import PackageNotFoundError, version as package_version
from pathlib import Path
from typing import Any

PROFILE_MANIFEST_SCHEMA_VERSION = "1.0"
PROFILE_MANIFEST_TYPE = "chart_contract.audit_profile_manifest"
PROFILE_BINDING_CANONICALIZATION = "audit-profile-semantics-v1"
PROFILE_BINDING_ALGORITHM = "sha256"
DEFAULT_PROFILE = "audit-v0.2"
PACKAGE_VERSION_FALLBACK = "0.2.0"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

SCOPE_NOTICE = (
    "The audit profile describes implemented chart-contract checks. Inspecting or matching "
    "this metadata is not scientific validation and does not prove a chart, claim, data set, "
    "or visual interpretation correct."
)
NOT_EVALUATED = (
    "whether the source data are accurate, representative, complete, or unbiased",
    "whether an analytical or statistical method is scientifically appropriate",
    "whether causal, diagnostic, or substantive interpretations are true",
    "whether declared user intent, provenance, caveats, or evidence metadata are truthful",
    "whether an arbitrary Vega-Lite composition is semantically complete beyond implemented checks",
)


@dataclass(frozen=True)
class RuleSpec:
    rule_id: str
    applies_to: tuple[str, ...]
    severities: tuple[str, ...]
    trigger: str
    known_boundary: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.rule_id,
            "applies_to": list(self.applies_to),
            "severities": list(self.severities),
            "trigger": self.trigger,
            "known_boundary": self.known_boundary,
        }


@dataclass(frozen=True)
class ProfileManifest:
    name: str
    description: str
    rules: tuple[RuleSpec, ...]

    def rule(self, rule_id: str) -> RuleSpec:
        for rule in self.rules:
            if rule.rule_id == rule_id:
                return rule
        raise KeyError(f"Unknown rule {rule_id!r} for profile {self.name!r}.")

    def to_dict(self) -> dict[str, Any]:
        rules = [rule.to_dict() for rule in self.rules]
        return {
            "schema_version": PROFILE_MANIFEST_SCHEMA_VERSION,
            "type": PROFILE_MANIFEST_TYPE,
            "tool": {
                "name": "chart-contract",
                "version": _package_version(),
            },
            "profile": {
                "name": self.name,
                "description": self.description,
            },
            "scientific_validation": False,
            "automatic_adjudication": False,
            "scope_notice": SCOPE_NOTICE,
            "not_evaluated": list(NOT_EVALUATED),
            "rule_count": len(rules),
            "rules": rules,
        }


@dataclass(frozen=True)
class AuditProfileBinding:
    algorithm: str
    canonicalization: str
    profile: str
    profile_manifest_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _r(
    rule_id: str,
    applies_to: tuple[str, ...],
    severities: tuple[str, ...],
    trigger: str,
    known_boundary: str,
) -> RuleSpec:
    return RuleSpec(rule_id, applies_to, severities, trigger, known_boundary)


AUDIT_V0_2 = ProfileManifest(
    name=DEFAULT_PROFILE,
    description=(
        "Deterministic claim, data, provenance, diagnostic, and visual-integrity checks "
        "implemented by chart-contract 0.2-era chart and Vega-Lite spec audits."
    ),
    rules=(
        _r("contract.claim.present", ("chart", "spec"), ("PASS", "FAIL"), "A chart/spec must declare an analytical claim.", "Claim presence does not establish that the claim is supported or true."),
        _r("contract.claim.consistency", ("spec",), ("PASS", "FAIL"), "When a spec embeds usermeta.claim, any separately supplied audit claim must match it exactly.", "Exact claim identity prevents claim swapping but does not establish that the claim is supported or true."),
        _r("contract.source.present", ("chart", "spec"), ("PASS", "WARN"), "Source/provenance metadata should be declared.", "A declared source is not independently verified."),
        _r("data.y.column", ("chart",), ("FAIL",), "The declared y field is missing from chart data.", "Column presence does not establish measurement validity."),
        _r("data.y.numeric", ("chart",), ("PASS", "FAIL"), "The declared y field must be numeric for quantitative chart intents.", "Numeric type does not establish that the metric is meaningful or correctly computed."),
        _r("labels.unit.present", ("chart", "spec"), ("PASS", "WARN"), "Quantitative values should declare a unit.", "A unit label is not checked against source-system semantics."),
        _r("labels.percent.representation", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Explicit percent presentation must declare whether raw values are fractions or percentage points; missing representation WARNs and unsupported/contradictory declarations FAIL.", "The declaration states scaling semantics but does not prove the upstream metric was computed correctly."),
        _r("labels.percent.format", ("spec",), ("PASS", "WARN", "FAIL"), "Fractional percent values should use percent axis formatting; percentage-point values must not use a formatter that multiplies by 100.", "The rule inspects explicit Vega-Lite quantitative axis formatting and does not infer hidden preprocessing or arbitrary expressions."),
        _r("contract.ratio.denominator", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Ratio-like metrics WARN when numerator/denominator identity is missing; declared v1/v2 ratio contracts must be closed, non-empty, and bound to the shown quantitative metric.", "V1 records identity only; v2 optionally verifies supplied arithmetic but cannot prove numerator or denominator selection is analytically correct."),
        _r("data.ratio.arithmetic", ("chart", "spec"), ("PASS", "FAIL"), "Opt-in v2 ratio contracts require reproducible numeric numerator/denominator evidence for every displayed ratio using the declared multiplier and absolute tolerance.", "Arithmetic matching does not establish numerator/denominator business validity, membership completeness, or suitability of the metric."),
        _r("contract.composition.declared", ("chart", "spec"), ("PASS", "FAIL"), "Opt-in grouped compare charts must bind a closed v1 two-period composition contract to visible period/subgroup/metric fields.", "Structural declarations cannot certify group meaning, causal comparability, or source lineage."),
        _r("data.composition.evidence", ("chart", "spec"), ("PASS", "FAIL"), "Recompute strict subgroup-by-period proportion evidence, validate displayed ratios and matched membership, and verify stored weighted-aggregate receipts.", "Arithmetic proof does not guarantee group definitions, sampling weights, or upstream cohort selection."),
        _r("data.stack.category_coverage", ("spec",), ("PASS", "FAIL"), "Opt-in normalized bar/area stacks require finite source evidence for every expected period/category cell, with explicit structural zeros distinguished from absent or unavailable observations.", "Expected category universes are operator-declared; coverage verifies supplied evidence, not upstream taxonomy correctness, normalization arithmetic, or source completeness."),
        _r("data.composition.reversal", ("chart", "spec"), ("PASS", "WARN"), "Warn when every matched subgroup changes in the same nonzero direction but the recomputed weighted aggregate changes in the opposite direction.", "A Simpson-type reversal is descriptive arithmetic, not proof of causation or confounding adjustment."),
        _r("data.ratio.denominator_basis", ("chart", "spec"), ("PASS", "FAIL"), "When a denominator_basis_field is declared, every supplied row must contain one non-empty denominator identity matching the declared denominator.", "Row-level basis identity catches mixed semantic denominators but does not prove each row actually belongs to the declared cohort or denominator population."),
        _r("contract.comparison.baseline", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Explicit numeric comparison claims WARN when baseline metadata is absent; declared comparison contracts must identify one visible baseline dimension and selector pair.", "Baseline identity makes the reference explicit but does not prove the chosen baseline is substantively appropriate."),
        _r("data.comparison.baseline", ("chart", "spec"), ("PASS", "FAIL"), "Declared baseline and target selectors must each resolve to exactly one finite numeric metric observation in supplied evidence.", "Unique resolution proves which observations were compared, not that those periods/categories are causally or scientifically comparable."),
        _r("contract.comparison.change", ("chart", "spec"), ("PASS", "FAIL"), "Declared absolute, percentage-point, percent-change, or ratio change must exactly match deterministic recomputation from the selected observations; stored receipts must remain fresh.", "Arithmetic parity does not establish that the selected metric or comparison framing is analytically appropriate."),
        _r("claim.comparison.change_semantics", ("chart", "spec"), ("PASS", "FAIL"), "Narrow explicit claim phrases using percent, percentage points, or ratio multipliers must match the comparison contract's change type and value.", "Only explicit numeric language is parsed; general comparative prose is not semantically interpreted."),
        _r("contract.time_window.period", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Temporal baseline comparisons WARN when explicit window metadata is missing; declared v1 time windows must be closed, canonical, and aligned with their declared calendar/rolling structure.", "Explicit period identity makes the exposure window inspectable but does not prove the periods are substantively comparable."),
        _r("data.time_window.completeness", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Complete-vs-incomplete period comparisons FAIL; two incomplete windows WARN; two complete windows PASS.", "Completeness declarations expose partial-period risk but do not prove source ingestion itself is complete."),
        _r("data.time_window.duration", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Unequal rolling-window durations FAIL; unequal calendar-period durations WARN; equal durations PASS.", "Calendar duration differences can be legitimate while still making raw exposure-sensitive totals difficult to compare."),
        _r("contract.grain.declared", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Repeated displayed-grain keys WARN when source grain is undeclared; declared v1 grain contracts must use explicit non-empty unique source/output field lists.", "A grain declaration states row identity but does not prove the keys are semantically correct or source joins are complete."),
        _r("data.grain.unique", ("chart", "spec"), ("PASS", "FAIL"), "Every supplied row must be unique and non-null at the declared source grain.", "Uniqueness catches duplicate/fanout keys but does not prove entity resolution or upstream deduplication logic is correct."),
        _r("contract.grain.aggregation", ("chart", "spec"), ("PASS", "FAIL"), "Many-to-one source-to-display grain requires an explicit supported aggregate; declared aggregation and grain receipts must match the final spec/evidence.", "Matching aggregation metadata proves structural arithmetic intent only; it does not establish that sum/mean/etc. is substantively appropriate."),
        _r("data.required.column", ("chart",), ("FAIL",), "A referenced x/y/group field is missing.", "The rule checks presence only, not semantic appropriateness."),
        _r("data.encoding.fields", ("spec",), ("PASS", "FAIL"), "Encoded Vega-Lite fields must exist in supplied or inline data.", "Only fields reconstructable from the audited spec/data are checked."),
        _r("data.encoding.quantitative", ("spec",), ("PASS", "FAIL"), "Quantitative encodings must map to numeric supplied data.", "Numeric type does not prove the encoding or aggregation is analytically appropriate."),
        _r("transform.inventory", ("spec",), ("PASS", "FAIL"), "Every explicit Vega-Lite transform is inventoried by kind and exact spec location; malformed or ambiguous transform entries FAIL.", "Inventory records declared spec structure only; it does not execute expressions or prove transformed values are correct."),
        _r("transform.declaration", ("spec",), ("PASS", "FAIL"), "Specs with explicit analytical transforms must declare the exact detected transform-kind set in usermeta.transform_contract.declared.", "An exact declaration makes transformations visible and stale declarations detectable; it is not approval, user consent, or analytical validation."),
        _r("transform.lineage.receipts", ("spec",), ("PASS", "FAIL"), "Every auditable transform occurrence must carry an exact structural lineage receipt with location, kind, operation digest, and bounded input/output field lineage.", "Receipt parity proves structural identity of declared transform metadata only; it does not execute expressions, validate analytical correctness, or prove upstream lineage."),
        _r("data.filter.receipts", ("spec",), ("PASS", "WARN", "FAIL"), "Opt-in filter_impact_contract v1: source-recompute sequential simple root field-filter row counts and operation hashes, failing malformed or stale claims and reviewing unsupported evidence.", "Only non-null typed field equal/oneOf/numeric comparison predicates and 1–20 root-level filters on up to 100,000 rows; does not execute arbitrary expressions, nested data flows, other transforms or external data lineage."),
        _r("data.filter.retention", ("spec",), ("PASS", "WARN"), "Report verified raw-to-final filter retention and WARN when final retained percentage is below an optional explicitly declared minimum.", "A passing threshold reflects only the operator's chosen minimum; raw-to-final evidence cannot prove the intended population or filter validity. Unknown evidence never passes."),
        _r("data.coverage.usable_rows", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Usable-row coverage across visible analytical fields PASSes at 90%+, WARNs from 50% to below 90%, and FAILs below 50%.", "Coverage measures complete-case visibility for the audited fields; it does not establish why values are missing, whether missingness is random, or whether complete rows are representative."),
        _r("data.coverage.group_balance", ("chart", "spec"), ("PASS", "WARN"), "Eligible comparison groups with at least five source rows WARN when usable-row coverage differs by 20 percentage points or more.", "Group coverage imbalance is a deterministic missingness signal, not evidence of bias, causality, or unequal population quality."),
        _r("data.not_empty", ("chart",), ("PASS", "WARN"), "First-party chart data should contain observations.", "Non-empty data can still be insufficient or biased."),
        _r("data.trend.min_points", ("chart", "spec"), ("PASS", "FAIL"), "Directional trend claims require at least two complete observations.", "Two observations establish only minimum directionality, not trend robustness."),
        _r("data.trend.x.ordered", ("chart",), ("PASS", "WARN"), "Trend x values should be datetime-like or ordered.", "Ordering does not prove temporal comparability or causal interpretation."),
        _r("data.distribution.value.numeric", ("chart", "spec"), ("PASS", "FAIL"), "Distribution/quantile metrics must exist and be numeric.", "Numeric type does not validate distributional interpretation."),
        _r("data.distribution.sample_size", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Distribution and quantile diagnostics FAIL below 5 usable observations, WARN for 5-19, PASS at 20+.", "Thresholds are deterministic guardrails, not statistical certification."),
        _r("data.distribution.group_sample_size", ("chart", "spec"), ("PASS", "WARN"), "Grouped distributions WARN when any non-null group has fewer than 10 usable rows.", "The threshold does not establish representativeness or equal precision across groups."),
        _r("readability.histogram.bins", ("chart", "spec"), ("PASS", "WARN"), "Integer histogram bin counts outside 5-50 WARN; default or custom-controlled binning passes.", "Readable bin counts do not prove the chosen binning preserves every relevant feature."),
        _r("visual.violin.sample_size", ("chart", "spec"), ("PASS", "WARN"), "Violin views WARN below 30 usable observations.", "The threshold is a readability guardrail, not density-estimation validation."),
        _r("stat.qq.reference_distribution", ("chart", "spec"), ("PASS", "FAIL"), "QQ audits support only the declared normal reference distribution.", "Passing does not prove normality."),
        _r("stat.qq.tie_density", ("chart", "spec"), ("PASS", "WARN"), "QQ audits WARN when fewer than half of 10+ observations are distinct.", "Tie density is only one failure mode for quantile interpretation."),
        _r("claim.qq.normality_support", ("chart", "spec"), ("PASS", "WARN"), "QQ audits WARN when outer-quantile deviation reaches 0.8 sample standard deviations.", "This deterministic visual heuristic is not a formal normality test."),
        _r("visual.qq.reference_line", ("chart", "spec"), ("PASS", "FAIL"), "QQ views require the supported fitted normal reference line.", "A reference line makes departures interpretable but does not certify model fit."),
        _r("data.residual.fitted.numeric", ("chart", "spec"), ("PASS", "FAIL"), "Residual diagnostics require numeric fitted values.", "Numeric fitted values do not establish model adequacy."),
        _r("data.residual.sample_size", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Residual diagnostics FAIL below 5 complete pairs, WARN for 5-19, PASS at 20+.", "The threshold does not guarantee power to detect all residual structure."),
        _r("data.residual.variation", ("chart", "spec"), ("PASS", "WARN"), "Residual diagnostics WARN when residuals have no variation.", "Variation alone does not imply residual behavior is acceptable."),
        _r("claim.residual.pattern_support", ("chart", "spec"), ("PASS", "WARN"), "Residual absence claims WARN at |correlation| >= 0.5 or ordered-thirds mean shift >= 1 residual SD.", "The heuristic does not exhaust heteroskedasticity, autocorrelation, leverage, or nonlinear structure."),
        _r("visual.residual.zero_reference", ("chart", "spec"), ("PASS", "FAIL"), "Residual views require a zero reference line.", "The line supports interpretation but does not validate residual assumptions."),
        _r("data.set_membership.columns", ("chart",), ("PASS", "FAIL"), "Set-membership audits require member plus two membership columns.", "Column declarations do not prove the universe definition is semantically complete."),
        _r("data.set_membership.member_unique", ("chart",), ("PASS", "FAIL"), "Set-membership member identifiers must be non-null, non-empty, and unique.", "Uniqueness does not prove entity resolution correctness."),
        _r("data.set_membership.binary", ("chart",), ("PASS", "FAIL"), "Membership columns must be booleans or integer 0/1 with no nulls.", "Binary encoding does not prove membership labels are correct."),
        _r("data.set_membership.region_counts", ("chart",), ("PASS", "FAIL"), "A-only, overlap, B-only, and neither counts must reconcile to the universe.", "Reconciliation checks arithmetic consistency, not semantic set validity."),
        _r("visual.set_membership.area_semantics", ("chart",), ("PASS", "FAIL"), "Set-membership rendering must declare schematic geometry and authoritative labels.", "Schematic circles are not area-proportional evidence."),
        _r("data.process_tree.columns", ("chart",), ("PASS", "FAIL"), "Process-tree audits require declared node, parent, label, and optional branch columns to exist.", "Column presence does not prove the documented process is complete or correct."),
        _r("data.process_tree.node_unique", ("chart",), ("PASS", "FAIL"), "Process-tree node identifiers must be non-null, non-empty, and unique.", "Identifier uniqueness does not prove node identity is semantically correct."),
        _r("data.process_tree.labels", ("chart",), ("PASS", "FAIL"), "Every process-tree node requires a non-empty display label.", "Readable labels do not prove process semantics are accurate."),
        _r("data.process_tree.root", ("chart",), ("PASS", "FAIL"), "A process tree must contain exactly one root node with no parent.", "A single root establishes topology only, not whether the process should have one conceptual entry point."),
        _r("data.process_tree.parent_reference", ("chart",), ("PASS", "FAIL"), "Every non-root parent reference must resolve to an existing node identifier.", "Reference integrity does not establish that the parent-child relationship is substantively correct."),
        _r("data.process_tree.acyclic", ("chart",), ("PASS", "FAIL"), "Process-tree parent relationships must be acyclic and reachable from the root.", "Acyclic structure does not prove the real process contains no loops or retries."),
        _r("visual.process_tree.structure", ("chart",), ("PASS",), "The first-party renderer preserves rooted topology, edge direction, and optional branch labels.", "The layout is schematic and does not encode duration, probability, importance, or causal strength."),
        _r("data.rank.category_unique", ("chart", "spec"), ("PASS", "FAIL"), "Rank evidence must contain at most one row per non-null category; duplicate categories FAIL instead of being silently aggregated.", "Uniqueness prevents ambiguous bar multiplicity but does not prove category definitions are semantically valid."),
        _r("contract.rank.top_n", ("chart", "spec"), ("PASS", "FAIL"), "Rank top_n must be None or a positive integer and uses the declared tie-inclusive cutoff policy.", "A valid top_n declaration does not establish that truncation is the best analytical presentation."),
        _r("contract.rank.truncation", ("chart", "spec"), ("PASS", "FAIL"), "Rank truncation must explicitly reconcile eligible, displayed, and omitted category counts; rank specs must preserve the reproducible selected category set.", "Count/filter parity makes omission inspectable but cannot prove externally declared source evidence is complete."),
        _r("data.rank.cutoff_tie", ("chart", "spec"), ("PASS", "WARN"), "Rank top-N selection WARNs when equal metric values cross the cutoff; all cutoff ties are included rather than silently broken.", "Tie preservation avoids arbitrary separation but can make displayed category count exceed top_n."),
        _r("visual.rank.sort_order", ("chart", "spec"), ("PASS", "FAIL"), "Rank bars must display categories in descending metric order with deterministic display ordering inside exact ties.", "Stable presentation ordering does not imply tied categories have distinct analytical ranks."),
        _r("contract.rank.comparison_set", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Truncated ranks should explicitly declare whether omitted categories are excluded or summed into an Other bucket; closed receipts must reconcile counts and metric totals.", "Explicit comparison-set behavior makes omission visible but does not prove the truncation or additive summary is analytically preferable."),
        _r("data.rank.omitted_metric_mass", ("chart", "spec"), ("PASS", "WARN"), "For non-negative metrics, omitted metric mass is reported and excluded sets WARN when omissions contain at least half of eligible metric mass; unavailable shares WARN.", "Metric-mass share is a deterministic completeness signal, not a universal materiality threshold or proof of business importance."),
        _r("visual.rank.other_bucket", ("chart", "spec"), ("PASS", "FAIL"), "aggregate_other ranks must sum exactly the omitted categories into one non-colliding Other bucket and pin it after the ranked categories.", "The Other bucket is a completeness summary rather than an analytical rank, and sum semantics do not prove the metric is substantively additive."),
        _r("contract.metric.definition", ("chart", "spec"), ("PASS", "FAIL"), "Declared metric identity must use a closed version-1 contract binding the shown quantitative field to one metric ID, definition, version, and optional row-level basis field.", "A matching declaration proves metadata consistency only; it does not establish that the business definition is correct, useful, or complete."),
        _r("data.metric.definition_basis", ("chart", "spec"), ("PASS", "FAIL"), "When a metric basis field is declared, every supplied row must carry one non-empty metric version matching the contract.", "Version consistency can detect definition drift in supplied evidence but cannot prove upstream computation followed the declared definition."),
        _r("contract.analysis_scope.identity", ("chart", "spec"), ("PASS", "FAIL"), "Declared analysis scope must use a closed version-1 contract with stable scope ID, definition, version, and optional paired row-level basis field/value.", "A matching scope declaration proves identity consistency only; it does not prove upstream filters or cohort logic implemented the declared definition."),
        _r("data.analysis_scope.basis", ("chart", "spec"), ("PASS", "FAIL"), "When a scope basis field/value is declared, every supplied row must carry one non-empty scope identity exactly matching the contract.", "Row-level scope identity can detect mixed evidence universes but cannot prove the underlying SQL/filter predicate is correct."),
        _r("contract.unit.conversion", ("chart", "spec"), ("PASS", "FAIL"), "Declared measurement-unit semantics must use a closed version-1 contract binding the shown metric to source/display units and identity or fixed-scale conversion semantics.", "A matching unit contract does not prove the selected unit system or conversion basis is substantively appropriate."),
        _r("data.unit.source_basis", ("chart", "spec"), ("PASS", "FAIL"), "When a source-unit basis field is declared, every supplied row must carry one non-empty source-unit identity matching the contract.", "Unit identity consistency cannot prove upstream values were measured correctly."),
        _r("data.unit.conversion_evidence", ("chart", "spec"), ("PASS", "FAIL"), "Fixed scale conversions require reconstructable source/display values and must reproduce display = source × factor for every complete observation.", "Arithmetic reproduction validates the declared fixed factor only; it does not validate time-varying FX, inflation, offsets, or external conversion provenance."),
        _r("contract.population.scope", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Explicit sample/census claim wording without a population contract WARNs; declared population semantics must use a closed census/sample contract with population identity, sample size, sampling method, and explicit generalization intent.", "A coherent population declaration does not prove the target population is correctly defined or fully covered."),
        _r("data.population.sample_count", ("chart", "spec"), ("PASS", "FAIL"), "When a sample-member field is declared, supplied row-level member identities must be complete, unique, and exactly reproduce the declared sample size.", "Member-count reconstruction validates supplied identities only and does not prove the sampling frame was complete."),
        _r("data.population.weights", ("chart", "spec"), ("PASS", "FAIL"), "When a weight field is declared, every supplied weight must be non-null, finite, numeric, and strictly positive.", "Valid weight values do not prove the weighting design, calibration targets, or variance estimation are correct."),
        _r("claim.population.generalization", ("chart", "spec"), ("PASS", "WARN"), "Explicit population-level generalization WARNs for convenience, quota, unknown, or other nonprobability sampling methods; descriptive samples and census/probability-method declarations pass.", "Sampling-method metadata is not proof of representativeness or unbiased population inference."),
        _r("contract.uncertainty.interval", ("chart", "spec"), ("PASS", "FAIL"), "Declared uncertainty semantics must use a closed version-1 contract binding one estimate field to distinct lower/upper fields, interval kind, level, and method.", "A coherent interval declaration does not prove the statistical method or coverage assumptions are appropriate."),
        _r("data.uncertainty.bounds", ("chart", "spec"), ("PASS", "FAIL"), "Interval evidence must be complete, finite, numeric, and satisfy lower <= estimate <= upper for every supplied observation.", "Valid bound ordering does not prove nominal coverage, calibration, or estimator correctness."),
        _r("visual.uncertainty.interval", ("spec",), ("PASS", "FAIL"), "Specs declaring uncertainty metadata must visibly bind the declared lower/upper fields as an interval rule.", "Visible error bars prove field binding only, not statistical interpretation or inferential validity."),
        _r("claim.uncertainty.semantics", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Explicit interval wording without metadata WARNs; declared interval kind/level must exactly match narrow claim phrases such as 95% CI or 90% credible interval.", "Claim parity does not imply significance, hypothesis-test validity, or that overlapping intervals have a universal interpretation."),
        _r("contract.reconciliation.control_total", ("chart", "spec"), ("PASS", "FAIL"), "Declared reconciliation semantics must bind one visible component field and one additive quantitative metric to a finite scalar control total using fixed sum semantics and optional absolute tolerance.", "A coherent control-total contract does not prove the control source is authoritative or that sum is substantively appropriate outside the supported additive boundary."),
        _r("data.reconciliation.components", ("chart", "spec"), ("PASS", "FAIL"), "Reconciliation evidence must contain one complete unique component row with one finite numeric additive metric value per component.", "Unique complete components prevent obvious double counting but do not prove the component taxonomy is collectively exhaustive or mutually exclusive upstream."),
        _r("data.reconciliation.total", ("chart", "spec"), ("PASS", "FAIL"), "Supplied component values and stored receipts must recompute to the declared control total within tolerance; failures expose residual and represented share when meaningful.", "Arithmetic reconciliation detects missing/double-counted mass against the declared control but does not identify which upstream component is wrong."),
        _r("contract.metric.directionality", ("chart", "spec"), ("PASS", "FAIL"), "Declared metric directionality must use a closed version-1 contract binding the shown quantitative field to higher_is_better, lower_is_better, or neutral.", "Directionality is semantic metadata; it does not prove the metric is a valid objective or that optimization is appropriate."),
        _r("claim.metric.directionality", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Narrow evaluative better/worse wording requires metric directionality and an explicit comparison baseline; mismatches between observed movement and declared direction FAIL.", "The parser does not infer utility from descriptive increase/decrease wording, targets, thresholds, or arbitrary sentiment."),
        _r("contract.metric.target", ("chart", "spec"), ("PASS", "FAIL"), "Declared target semantics must use a closed version-1 contract binding one shown quantitative metric to one scalar target, selector, supported operator, and non-negative absolute tolerance.", "A coherent target contract does not prove the target is appropriate, achievable, material, or policy-optimal."),
        _r("data.metric.target_observation", ("chart", "spec"), ("PASS", "FAIL"), "The declared selector must resolve to exactly one finite observed metric value and durable observed-value/gap/status receipts must match supplied evidence.", "Observation parity proves which value was tested against the target, not that the chosen observation or target is analytically fair."),
        _r("visual.metric.target", ("spec",), ("PASS", "FAIL"), "Specs declaring target metadata must visibly encode the declared scalar target as a rule.", "A visible threshold line proves display binding only, not that the target is authoritative or meaningful."),
        _r("claim.metric.target_semantics", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Narrow met/missed-target wording without metadata WARNs; declared target status must match the selected observation, operator, target, and tolerance.", "Claim parity does not establish business success, materiality, causality, or statistical significance."),
        _r("claim.metric.target_uncertainty", ("chart", "spec"), ("WARN",), "When valid target and interval contracts bind the same metric and the selected point estimate meets its target, WARN if either interval endpoint fails the same operator and tolerance.", "Descriptive interval-versus-target comparison only; no significance, probability of attainment, calibration, or hypothesis-test conclusion is inferred."),
        _r("contract.observation.status", ("chart", "spec"), ("PASS", "FAIL"), "Explicit observation status must bind one descriptive metric to a distinct state field with a closed four-state version-1 receipt.", "Status metadata does not prove the upstream observation process or the reason values are missing."),
        _r("data.observation.values", ("chart", "spec"), ("PASS", "FAIL"), "Observed values must be finite numeric; structural zeros must equal zero; missing and suppressed states must carry null metric values.", "Valid status/value parity prevents some silent zero filling, not hidden upstream imputation before evidence is supplied."),
        _r("data.observation.receipts", ("spec",), ("PASS", "FAIL"), "Stored counts for observed, structural_zero, missing, and suppressed must match supplied evidence exactly.", "Matching counts prove supplied evidence identity, not missingness mechanism or business validity."),
        _r("contract.freshness.declared", ("chart", "spec"), ("PASS", "FAIL"), "Opt-in freshness contracts require closed v1 metadata with an explicit audit date, evidence date column, finalized cutoff, maximum age, and finalization requirement.", "The reference date is operator-declared; it is not verified against a real-time clock or trusted source."),
        _r("data.freshness.evidence", ("chart", "spec"), ("PASS", "FAIL"), "Audit original ISO-dated evidence and rederive latest observation date and row-count receipts; reject missing data and stale receipts.", "Matching supplied dates and counts do not independently authenticate ingestion or upstream completeness."),
        _r("data.freshness.age", ("chart", "spec"), ("PASS", "FAIL"), "Block data newer than the declared audit date or older than the explicit maximum acceptable age.", "The age limit is an operator policy, not a universal indicator of analytical suitability."),
        _r("data.freshness.finalization", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Warn on data after the finalized-through cutoff, or block if finalization was explicitly required.", "A declared finalization cutoff does not prove the underlying source is truly finalized."),
        _r("contract.trend.cadence", ("chart", "spec"), ("PASS", "FAIL"), "Opt-in trend cadence requires a closed daily/weekly/monthly v1 contract bound to the displayed date field.", "Declaring a cadence does not prove the source should generate a value in every period."),
        _r("data.trend.cadence_evidence", ("chart", "spec"), ("PASS", "FAIL"), "Validate unique canonical source dates on the declared calendar grid; recompute first/last dates and missing-period receipts.", "Internal date coverage does not prove source-system completeness, and off-grid dates may indicate an incorrect declaration."),
        _r("data.trend.cadence", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Detect missing internal daily, weekly, or first-of-month periods; warn by default or block when complete cadence is required.", "V1 infers no leading/trailing gaps; v2 checks them only when explicitly bounded. No missing periods are imputed."),
        _r("data.trend.cadence.boundaries", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "When a closed v2 cadence contract declares expected_start or expected_end, compare its explicitly expected leading/trailing daily, weekly or monthly slots to source evidence.", "Only declared boundaries are checked; a complete-looking window cannot prove upstream reporting completeness or infer any undeclared horizon."),
        _r("contract.trend.cadence_groups", ("chart", "spec"), ("PASS", "FAIL"), "Opt-in grouped trend cadence requires a closed group inventory, frequency and visible date/color bindings.", "The operator defines expected groups; an omitted group cannot be inferred without declaration."),
        _r("data.trend.cadence_groups_evidence", ("chart", "spec"), ("PASS", "FAIL"), "Recompute the complete canonical reporting-period × declared-group grid from original unique (date, group) source rows and verify closed receipts.", "Source grid parity does not prove upstream ETL completeness or whether absent subgroup observations should exist."),
        _r("data.trend.cadence.groups", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Flag each missing group-period cell including a wholly missing expected group; WARN if optional or FAIL when complete grid is required.", "No missing rows are filled; the reporting horizon and expected groups are operator declarations, not inferred source truth."),
        _r("contract.trend.influence", ("chart", "spec"), ("PASS", "FAIL"), "An opt-in closed v1 influence declaration binds displayed trend x and y to the unaggregated source rows.", "The contract is not a statistical model selection, significance test, or proof of an underlying trend."),
        _r("data.trend.influence_evidence", ("chart", "spec"), ("PASS", "FAIL"), "Require unique finite numeric/date x, finite metric y, 5–2000 complete observations and reproducible OLS/leave-one-out receipts.", "The source rows and their x/y values are supplied evidence; passing does not authenticate source collection or eliminate omitted-variable bias."),
        _r("stat.trend.influence", ("chart", "spec"), ("PASS", "WARN"), "WARN when removing any single observation reverses the full-data OLS slope sign outside a small scale-relative numerical tolerance.", "Direction reversals are descriptive leave-one-out sensitivity, not significance, causality, stationarity, or effect-size materiality."),
        _r("readability.rank.category_count", ("chart",), ("PASS", "WARN"), "Rank charts WARN when category count exceeds the implemented readability limit.", "Category-count heuristics do not determine the best presentation for every audience."),
        _r("readability.color.category_count", ("chart", "spec"), ("PASS", "WARN"), "Color encodings WARN above eight observed categories.", "The rule does not certify accessibility or perceptual separability."),
        _r("claim.causal_support", ("chart", "spec"), ("PASS", "WARN"), "Causal language without caveat or declared causal evidence metadata WARNs.", "Metadata is declarative; the audit does not independently establish causal identification."),
        _r("claim.event_without_caveat", ("chart",), ("WARN",), "An event annotation paired with no caveat creates a timing-based causal-inference warning.", "The rule cannot determine whether viewers will infer causality in every context."),
        _r("contract.filters.implied", ("chart",), ("WARN",), "Claims implying a filter/time window WARN when filters metadata is absent.", "Text heuristics cannot reconstruct every implicit analytical scope."),
        _r("labels.title.quality", ("chart", "spec"), ("PASS", "WARN"), "Missing or generic titles WARN; specific titles pass.", "Title specificity does not establish claim correctness."),
        _r("visual.intent.match", ("chart",), ("PASS", "FAIL"), "First-party chart intent must match a supported renderer contract.", "A supported intent does not make the visual analytically optimal."),
        _r("visual.integrity.decoration", ("chart", "spec"), ("PASS", "WARN", "FAIL"), "Decorative/chartjunk-like terms WARN for charts/non-arc specs and FAIL for arc specs.", "Pattern detection cannot identify every distracting or misleading design choice."),
        _r("scale.bar.nonzero_baseline", ("spec",), ("PASS", "FAIL"), "Quantitative bar axes FAIL when scale.zero is false.", "The rule covers explicit Vega-Lite baseline controls, not every preprocessing transform."),
        _r("scale.bar.explicit_domain_zero", ("spec",), ("FAIL",), "Explicit numeric bar domains that exclude zero FAIL.", "Dynamic domain expressions cannot always be proven to preserve zero."),
        _r("scale.override.authorization", ("spec",), ("PASS", "FAIL"), "Quantitative x/y scale overrides require explicit user-request metadata.", "The declaration records intent; it does not prove the user actually requested the override."),
        _r("visual.scale.clipped_data", ("spec",), ("PASS", "WARN"), "For explicit numeric quantitative x/y scale bounds, check direct untransformed plotted source observations against the declared visible axis interval, including authorized zooms; warn for out-of-range or unverifiable values.", "An off-axis value may be clipped or off-plot depending on mark/renderer settings. Layered or transformed, dynamic, and unbound evidence is not asserted to be verified; this is not a visual render or causality check."),
        _r("visual.scale.log_domain", ("spec",), ("PASS", "WARN", "FAIL"), "When an explicit quantitative x/y axis uses Vega-Lite log scaling, FAIL zero/cross-sign evidence or a contradictory fixed domain, PASS same-sign finite source evidence with compatible domain, WARN when shape/domain/evidence cannot be verified.", "Vega supports negative-only log domains; this check does not simulate actual rendering, execute Vega-Lite transforms, or cover implicit config-level scales and color encodings."),
        _r("visual.dual_axis.review", ("spec",), ("WARN",), "WARN when two or more distinct directly encoded quantitative y measures share one layered view with explicit resolve.scale.y=independent.", "Independent y scales are sometimes intentional; this is a review signal, not a correlation test, scale audit, or universal ban. Non-overlaid panels and shared-scale layers are out of scope."),
        _r("scale.normalization.authorization", ("spec",), ("PASS", "FAIL"), "Native Vega-Lite normalization requires explicit user-request metadata.", "The rule cannot reconstruct semantic normalization hidden in arbitrary transforms or preprocessed data."),
        _r("visual.arc.category_count", ("spec",), ("PASS", "FAIL"), "Arc specs FAIL above six observed categories.", "A passing category count does not make an arc chart the best comparison form."),
    ),
)

_PROFILE_MANIFESTS = {AUDIT_V0_2.name: AUDIT_V0_2}
_RULE_REGISTRY = {rule.rule_id: rule for rule in AUDIT_V0_2.rules}


def _package_version() -> str:
    try:
        return package_version("chart-contract")
    except PackageNotFoundError:
        return PACKAGE_VERSION_FALLBACK


def supported_profiles() -> tuple[str, ...]:
    return tuple(_PROFILE_MANIFESTS)


def get_profile_manifest(name: str = DEFAULT_PROFILE) -> ProfileManifest:
    try:
        return _PROFILE_MANIFESTS[name]
    except KeyError as exc:
        supported = ", ".join(supported_profiles())
        raise ValueError(f"Unsupported profile {name!r}. Supported profiles: {supported}.") from exc


def validate_rule_emission(rule_id: str, severity: str) -> None:
    try:
        rule = _RULE_REGISTRY[rule_id]
    except KeyError as exc:
        raise ValueError(f"Audit rule {rule_id!r} is not registered in {DEFAULT_PROFILE}.") from exc
    if severity not in rule.severities:
        allowed = ", ".join(rule.severities)
        raise ValueError(
            f"Audit rule {rule_id!r} emitted severity {severity!r}; allowed severities: {allowed}."
        )


def build_audit_profile_binding(
    manifest: ProfileManifest | Mapping[str, Any] | None = None,
) -> AuditProfileBinding:
    if manifest is None:
        payload = get_profile_manifest().to_dict()
    elif isinstance(manifest, ProfileManifest):
        payload = manifest.to_dict()
    else:
        payload = dict(manifest)

    semantic_payload = _semantic_manifest_payload(payload)
    profile = semantic_payload["profile"]
    return AuditProfileBinding(
        algorithm=PROFILE_BINDING_ALGORITHM,
        canonicalization=PROFILE_BINDING_CANONICALIZATION,
        profile=str(profile["name"]),
        profile_manifest_sha256=_sha256_json(semantic_payload),
    )


def audit_profile_binding_from_dict(payload: Mapping[str, Any]) -> AuditProfileBinding:
    required = {"algorithm", "canonicalization", "profile", "profile_manifest_sha256"}
    missing = sorted(required - set(payload))
    if missing:
        raise ValueError(f"Audit profile binding is missing required field(s): {', '.join(missing)}")
    algorithm = payload["algorithm"]
    canonicalization = payload["canonicalization"]
    profile = payload["profile"]
    digest = payload["profile_manifest_sha256"]
    if algorithm != PROFILE_BINDING_ALGORITHM:
        raise ValueError(f"Unsupported audit profile binding algorithm: {algorithm!r}")
    if canonicalization != PROFILE_BINDING_CANONICALIZATION:
        raise ValueError(f"Unsupported audit profile canonicalization: {canonicalization!r}")
    if not isinstance(profile, str) or not profile:
        raise ValueError("Audit profile binding profile must be a non-empty string.")
    if not isinstance(digest, str) or _SHA256_RE.fullmatch(digest) is None:
        raise ValueError("Audit profile binding digest must be a lowercase SHA-256 hex digest.")
    return AuditProfileBinding(
        algorithm=algorithm,
        canonicalization=canonicalization,
        profile=profile,
        profile_manifest_sha256=digest,
    )


def load_profile_manifest(path: str | Path) -> dict[str, Any]:
    manifest_path = Path(path)
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Profile manifest file not found: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Profile manifest is not valid JSON: {manifest_path}: {exc.msg}"
        ) from exc
    if not isinstance(payload, Mapping):
        raise ValueError("Profile manifest root must be an object/mapping.")
    _semantic_manifest_payload(payload)
    return dict(payload)


def _semantic_manifest_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    if payload.get("type") != PROFILE_MANIFEST_TYPE:
        raise ValueError(
            f"Expected profile manifest type {PROFILE_MANIFEST_TYPE!r}; got {payload.get('type')!r}."
        )
    if payload.get("schema_version") != PROFILE_MANIFEST_SCHEMA_VERSION:
        raise ValueError(
            "Unsupported profile manifest schema version: "
            f"{payload.get('schema_version')!r}."
        )
    profile = payload.get("profile")
    rules = payload.get("rules")
    if not isinstance(profile, Mapping) or not isinstance(profile.get("name"), str):
        raise ValueError("Profile manifest must contain profile.name.")
    if not isinstance(rules, list):
        raise ValueError("Profile manifest rules must be a list.")
    if payload.get("rule_count") != len(rules):
        raise ValueError("Profile manifest rule_count does not match rules length.")
    return {
        "profile": dict(profile),
        "scientific_validation": payload.get("scientific_validation"),
        "automatic_adjudication": payload.get("automatic_adjudication"),
        "scope_notice": payload.get("scope_notice"),
        "not_evaluated": payload.get("not_evaluated"),
        "rule_count": payload.get("rule_count"),
        "rules": rules,
    }


def _sha256_json(value: Any) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
