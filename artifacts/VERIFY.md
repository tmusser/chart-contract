# VERIFY

## CLI demo (2026-12-13)

Python 3.12 ran 988 tests successfully (395 warnings), including exported spec replay, existing directory protection and read-only text/Markdown runs. Installed the wheel in a separate environment with system dependencies and confirmed BLOCK, REVIEW and READY from outside the checkout.

2026-12-02 - Normalized stack category inventory (PR branch)

- Branch: `feat/stack-category-coverage` against `main`.
- Added opt-in external Vega-Lite `data.stack.category_coverage` source evidence rule for visibly normalized bar/area stacks.
- Deterministic checks: per-period expected category grid, numeric evidence, explicit structural zeros, unavailable missing/suppressed rows, duplicates, extra source cells, malformed metadata, and visible bindings.
- Added regression cases in `tests/test_stack_category_coverage.py` and user documentation in `docs/STACK_CATEGORY_COVERAGE.md`.
- Verification status: tests added, but execution not available in this connector-only session. Review GitHub Actions on the PR before merging; do not report a passing suite without execution.


2026-12-01 - Cross-check target attainment and uncertainty

- Branch: `feat/target-uncertainty`.
- Base: `main` at `cd53254c4bbc1230b9e669adc57bc80b8ebe7445`.
- Added parameterized chart/spec tests for both threshold directions, equality, tolerance, boundary contact, missed points, unrelated rows, invalid bounds and stale receipts.
- Initial CI run `46671951299`: all four Python lanes reported 961 passed and three failed (stale audit-profile count assertions: 128 vs 129); wheel build/install passed. Target-uncertainty tests passed in all lanes.
- Updated three count assertions to 129 without relaxing manifest/documentation parity. Follow-up CI pending.
- Review semantics: WARN only, descriptive, no significance inference.

2026-10-23 - Add explicit observation-state semantics

Environment:
- Branch: `agent/observation-status-contract`
- Base: `main` at `d943f57e6a01021c4de746a05f8f032cb7580603`
- Pull request: #34 (`feat: audit missing versus zero observation semantics`)
- Initial CI run #298 (`40002265352`) exposed two overly strict test assumptions: an independent legacy REVIEW in the chart audit and omission of explicit evidence in the spec round-trip test.
- The tests were corrected without relaxing observation-state validation.
- Code-bearing GitHub Actions CI run #299 (`40002430312`) on head `000b604729e155ec3812eb232bd41dc0488ec56f` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- Existing CLI verdict/diagnostic/semantic traps -> PASSED
- New zero-filled missing-observation CLI BLOCK trap -> PASSED
- Build and isolated wheel install/smoke -> PASSED

Verified behavior:
- First-party trend, rank, and compare accept an optional `observation_status_field`;
- an opt-in closed v1 contract binds the shown quantitative metric to a separate status field;
- allowed statuses: observed, structural_zero, missing, suppressed;
- observed values must be finite numerics, including genuine zero;
- structural_zero requires numeric zero;
- missing/suppressed require null values and BLOCK if a non-null value (including zero) is supplied;
- unsupported states, absent status/value fields, null observed values, nonzero structural zeros, non-finite values, and booleans fail;
- first-party rendering refuses contradictory states and preserves exact four-state count receipts;
- external spec audits require the declared metric to remain a displayed quantitative field and the original data to be reconstructable;
- spec re-audits recompute four-state counts and block stale metadata or malformed/extra fields;
- absence of a status contract remains opt-in and does not invent status semantics;
- profile/documentation count moves from 102 to 105 rules.

Important boundary:
- A passing status contract verifies consistency against the *supplied* data only, not correct upstream status classification.
- It does not automatically fill, interpolate, normalize, rescale, or drop source rows.
- It does not certify missingness mechanism, suppression policy, or the exact visual glyph used for gaps by Vega-Lite.
- Existing coverage rules still independently review or block insufficient visible non-null evidence.

Remaining risks:
- A status can be consistently but incorrectly labeled upstream.
- Upstream zero-filling before the supplied audit evidence cannot be detected without a retained status/source receipt.
- V1 recognizes four fixed status strings; richer censoring and detection-limit semantics remain separate work.
- The three new rules intentionally change audit-profile semantic identity; older bound reports require re-audit.

Next safest task:
- Confirm final VERIFY/HANDOFF documentation-only head CI is green.
- Review PR #34 without merging automatically.
- Keep censoring thresholds, detection limits, per-series gap rendering, and missingness-mechanism analysis as future scopes.

2026-10-22 - Add analysis-scope identity contracts

Environment:
- Branch: `agent/analysis-scope-contract`
- Base: `main` at `babf9efd8f008e4b7020c5eacf6328be9048fd16`
- Pull request: #33 (`feat: audit analysis scope identity`)
- Code-bearing GitHub Actions CI run #294 (`39857374077`) on head `68b5db01cea5336bfc3656df6a55eba6aca2a5ff` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- all existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, metric-definition, unit-conversion, population, uncertainty, reconciliation, directionality, and target traps -> PASSED
- new mixed-analysis-scope CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept optional `scope_id`, `scope_definition`, `scope_version`, `scope_basis_field`, and `scope_basis_value`;
- analysis-scope identity is opt-in and is never inferred from metric names, metric definitions, source strings, chart titles, or existing free-form `filters` metadata;
- once any scope identity metadata is supplied, scope ID/definition/version are required together and must be non-empty strings;
- optional row-level scope basis field/value must be declared together or both omitted;
- first-party specs preserve a closed `usermeta.analysis_scope_contract`;
- metadata-only scope identity remains valid when no row-level basis evidence is claimed;
- when a scope basis is declared, the field must exist and every supplied row must carry one non-null, non-blank string identity;
- mixed scope identities such as `us_paid_v1` and `all_customers_v1` fail `data.analysis_scope.basis`;
- a uniform row-level identity that disagrees with the declared basis value also blocks;
- first-party rendering refuses to stamp a scope contract over inconsistent row-level evidence;
- external scope contracts with row-level basis metadata require reconstructable supplied evidence;
- closed-schema extra fields and partial declarations block;
- absence of scope metadata does not invent scope semantics or downgrade ordinary artifacts;
- machine-readable profile/documentation parity moves from 100 to 102 rules.

Important policy boundary:
- A passing analysis-scope contract establishes declared filtered/cohort universe identity only.
- It does not prove upstream SQL/Python/dbt actually implemented the stated scope.
- It does not execute arbitrary filter expressions or compare free-text scope definitions for semantic equivalence.
- Existing `filters` metadata remains lightweight presentation/provenance and is not treated as executable filter proof.
- A stable metric definition and stable scope identity remain separate contracts because either can drift independently.

Remaining risks:
- A consistently wrong scope label can still be internally coherent.
- V1 does not hash or replay executable filter logic.
- V1 checks one optional row-level scope identity field rather than independently proving entity membership.
- Upstream cohort drift within a stale scope version remains undetectable.
- Adding two new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF documentation head remains green.
- Review and merge PR #33 if explicit scope identity and strict row-level drift blocking match the intended v1.
- Keep executable filter lineage, cohort-membership proofs, predicate normalization, and semantic-equivalence checks as separate future work.

2026-10-21 - Add metric target threshold contracts

Environment:
- Branch: `agent/metric-target-contract`
- Base: `main` at `c8e58c006a7215d9b89ed7db7c309e49a0ba9848`
- Pull request: #31 (`feat: audit metric target thresholds`)
- CI run #285 (`39621270743`) correctly exposed malformed target API parameter insertion in `Chart.trend()` / `Chart.compare()`.
- CI run #286 (`39621431123`) correctly exposed target tests that accidentally exercised existing ratio-semantics and one-row-trend guardrails.
- The API signature was repaired; target tests/trap were made scope-neutral rather than weakening those existing rules.
- Corrected current-head GitHub Actions CI run #289 (`39621792558`) on head `3820a91296644f38ca874c160c1ebe3a06f38613` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- all existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, metric-definition, unit-conversion, population, uncertainty, reconciliation, and directionality traps -> PASSED
- new target-status-claim-mismatch CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend` and `compare` accept optional `metric_target`, `target_operator`, `target_selector_field`, `target_selector_value`, and `target_tolerance`;
- target semantics are opt-in and remain independent from metric directionality;
- supported v1 operators are `at_least`, `at_most`, and `equal`;
- target tolerance is an explicit finite non-negative absolute tolerance and defaults to zero;
- target selection never infers latest/rightmost/max-date/comparison-target rows; the selector must resolve to exactly one supplied observation;
- the selected metric observation must be finite numeric evidence;
- first-party specs preserve a closed `usermeta.target_contract` containing metric/selector identity, target/operator/tolerance, observed-value receipt, signed target gap, and recomputed target-met boolean;
- external re-audits recompute the selected observation, gap, and status and block stale receipts;
- first-party trend/compare specs visibly render the scalar target as a datum-backed rule rather than fabricating a source-data row;
- external target metadata must remain visibly bound to a rule at the exact declared target; removed or moved target rules fail `visual.metric.target`;
- narrow met-target wording includes forms such as `met target`, `meets target`, `hit target`, `reached target`, and `target was met`;
- narrow missed-target wording includes `missed target`, `misses target`, and `target was missed`;
- explicit met/missed wording without target metadata produces REVIEW;
- met/missed wording that disagrees with recomputed target status blocks;
- mixed met+missed wording blocks as ambiguous;
- ordinary claims do not invent target semantics;
- phrases such as above/below target, on track, healthy, acceptable, dynamic targets, and ranges remain outside v1;
- the hero trap keeps contract, evidence receipts, and visible target rule valid while selected value 0.76 misses an at-least 0.80 target and the claim incorrectly says the target was met -> BLOCK;
- machine-readable profile/documentation parity moves from 96 to 100 rules.

Important policy boundary:
- A passing target contract establishes one selected-observation/threshold comparison and narrow claim parity only.
- It does not prove the target is authoritative, rational, material, achievable, or statistically meaningful.
- Directionality never implies a target operator, and a target operator never establishes metric utility.
- `target_gap` is a signed arithmetic receipt only; its sign is not interpreted as good/bad.
- chart-contract does not infer target selection from row order or time ordering.
- V1 does not model acceptable bands, dynamic/time-varying targets, multiple thresholds, target ownership/authority, or optimization policy.

Remaining risks:
- A wrong or stale target can still be consistently declared.
- A selector can choose a valid but analytically unfair observation.
- Scalar arithmetic uses floating-point comparison/tolerance rather than exact decimal accounting.
- The visual audit establishes exact structural target-rule binding but does not prove viewers interpret the line correctly.
- Narrow target wording intentionally leaves broader goal language uninterpreted.
- Adding four new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF documentation head remains green.
- Review and merge PR #31 if explicit scalar targets, exact selected-observation receipts, visible target binding, and narrow met/missed semantics match the intended v1.
- Keep acceptable ranges, dynamic targets, target provenance/ownership, materiality, and multi-objective policy as separate future work.

2026-10-18 - Add control-total reconciliation contracts

Environment:
- Branch: `agent/control-total-reconciliation`
- Base: `main` at `269d5fe49ab687484a8aed5354eab1206ceb55f4`
- Pull request: #29 (`feat: audit control total reconciliation`)
- Initial CI run #276 (`39152937739`) correctly exposed an internally inconsistent stale-receipt test fixture.
- Corrected code-bearing GitHub Actions CI run #277 (`39153019498`) on head `9512ebded454e6f510b0ef3e2e974187d5936abf` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- all existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, metric-definition, unit-conversion, population, and uncertainty traps -> PASSED
- new control-total-gap CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `rank` and `compare` accept optional `control_total`, `control_total_source`, and `reconciliation_tolerance`;
- reconciliation is opt-in and fixed to additive `sum` semantics in v1;
- trend/time evidence is intentionally excluded from reconciliation v1;
- the contract binds the chart/spec component field and quantitative metric field to one finite scalar control total;
- optional tolerance must be finite and non-negative;
- component labels must be complete, non-blank, and unique;
- component metric values must be complete, numeric, finite, and non-boolean;
- first-party rendering refuses duplicate/malformed component evidence and totals outside the declared tolerance;
- first-party specs preserve durable component count, component total, residual, represented share, control source, and tolerance receipts;
- represented share is emitted only when the control total is positive and all component values are non-negative;
- external specs require the declared component field to remain visibly encoded and the metric field to remain quantitative;
- external reconciliation receipts are replayed against supplied evidence and stale-but-internally-coherent receipts fail `data.reconciliation.total`;
- percent/rate/ratio metrics are rejected from generic sum reconciliation;
- a control-total gap fails `data.reconciliation.total` while keeping the contract structurally valid and inspectable;
- the hero trap reports component total 9.1M vs control total 11.8M, residual 2.7M, represented share 77.1%, verdict BLOCK;
- no Unknown/Other/balancing component is synthesized automatically;
- reconciliation applies to supplied component evidence and does not replace independent rank/top-N comparison-set omission semantics;
- machine-readable profile/documentation parity moves from 91 to 94 rules.

Important policy boundary:
- A passing reconciliation establishes arithmetic consistency against the declared control total only.
- It does not prove the control source is authoritative, the component taxonomy is conceptually complete, or the metric is universally additive.
- Duplicate component labels block instead of being silently aggregated.
- Residuals are surfaced, not explained or repaired automatically.
- Top-N display completeness remains governed independently by rank/comparison-set contracts.

Remaining risks:
- A wrong control total can still be consistently declared.
- `control_total_source` is descriptive metadata and is not authenticated.
- V1 supports one scalar control and one fixed sum decomposition only.
- Components with legitimate accounting adjustments or multi-row identities need upstream modeling or a future richer contract.
- Floating-point arithmetic uses deterministic tolerance/isclose semantics rather than exact decimal accounting.
- External transforms can alter visible component sets; reconciliation certifies supplied evidence while transform/rank policies independently govern display behavior.
- Adding three new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #29 if scalar additive reconciliation and no-auto-balancing semantics match the desired v1.
- Keep hierarchical/multi-control reconciliation, accounting adjustments, and exact-decimal financial reconciliation as separate future work.

2026-10-17 - Add uncertainty interval contracts

Environment:
- Branch: `agent/uncertainty-interval-contract`
- Base: `main` at `9ad28b1ef6d9237a8378903204f38de7355feebb`
- Pull request: #28 (`feat: audit uncertainty interval semantics`)
- Code-bearing GitHub Actions CI run #273 (`39072662559`) on head `1fadcb22201c396c5f4bdbc68bcf22b8fd051791` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- all existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, metric-definition, unit-conversion, and population traps -> PASSED
- new interval-claim-mismatch CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend` and `compare` accept optional interval lower/upper fields, kind, level, and method;
- supported interval kinds are `confidence`, `credible`, `prediction`, and `bootstrap`;
- the closed v1 contract binds the chart's shown estimate field to distinct lower/upper fields;
- interval level must be finite and strictly between 0 and 1;
- interval method must be a non-empty explicit identity;
- every supplied estimate/lower/upper triplet must be complete, numeric, finite, and satisfy `lower <= estimate <= upper`;
- malformed or stale bounds fail `data.uncertainty.bounds` and first-party rendering refuses them;
- first-party trend/compare output visibly renders the interval using a Vega-Lite rule layer;
- external specs must visibly bind the declared estimate plus lower/upper interval fields; deleted/rewired interval layers or stale estimate bindings fail `visual.uncertainty.interval`;
- narrow explicit wording such as `95% CI`, `95% confidence interval`, `90% credible interval`, `80% prediction interval`, and `95% bootstrap interval` is recognized;
- explicit interval wording without uncertainty metadata emits REVIEW;
- explicit claim kind/level mismatches fail `claim.uncertainty.semantics`;
- the comparison-change parser no longer misreads interval levels such as `95% CI` as percent-change claims;
- grouped compare interval rendering remains auditable;
- closed-schema extra fields and partial interval declarations block;
- uncertainty semantics are not added to rank v1 because top-N/aggregate-Other interval composition is intentionally deferred;
- machine-readable profile/documentation parity moves from 87 to 91 rules.

Important policy boundary:
- A passing uncertainty contract establishes field identity, bound integrity, visible binding, and narrow explicit claim parity only.
- It does not prove nominal interval coverage, calibration, statistical significance, model adequacy, bootstrap validity, or Bayesian/frequentist interpretive equivalence.
- Interval overlap/non-overlap is never converted into a significance or hypothesis-test conclusion.
- General uncertainty prose is not machine-interpreted into formal interval semantics.

Remaining risks:
- Interval method labels are descriptive strings and can be consistently wrong.
- V1 does not recompute confidence/credible/prediction/bootstrap intervals from upstream estimator inputs.
- V1 does not represent asymmetric methods beyond supplied lower/upper bounds or validate their construction.
- V1 does not model simultaneous/multiple-comparison intervals or covariance across estimates.
- Rank/top-N interval semantics remain outside v1.
- Adding four new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #28 if explicit interval identity/visible-binding semantics match the desired v1.
- Keep statistical significance, hypothesis tests, simultaneous intervals, and formal calibration/coverage diagnostics as separate future contracts.

2026-10-16 - Add population sampling scope contracts

Environment:
- Branch: `agent/population-sampling-contract`
- Base: `main` at `8709096777f7d4ebceeea69290dd3e52034b0cf4`
- Pull request: #27 (`feat: audit population sampling scope`)
- Code-bearing GitHub Actions CI run #269 (`38989751879`) on head `226f55a1a671dbddc196d0381d3103f52dcaf993` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- all existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, metric-definition, and unit-conversion traps -> PASSED
- new convenience-sample population-generalization REVIEW trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept optional population/sampling metadata;
- closed v1 contracts distinguish `sample` from `census` evidence and preserve target-population identity;
- sample contracts require positive sample size, non-census method, and `sample_size < population_size` when population size is declared;
- census contracts require `sampling_method="census"`, declared population size, and exact sample/population size equality;
- DataFrame row count is never silently treated as sample size;
- optional `sample_member_field` reconstructs sample count only when supplied row-level evidence is one member per row;
- member evidence must be non-null/non-blank, unique, and exactly reproduce declared sample size;
- first-party rendering refuses invalid reconstructable member evidence;
- optional `weight_field` values must be complete, numeric, finite, and strictly positive;
- population generalization is explicit metadata rather than open-ended claim-text inference;
- explicit `sample of`, `sampled from`, `survey respondent(s)`, or `census of` claim wording without a population contract emits `contract.population.scope=WARN` / REVIEW;
- convenience/quota/unknown/other sampling plus `generalizes_to_population=true` emits `claim.population.generalization=WARN` / REVIEW;
- descriptive nonprobability samples can remain READY when population generalization is false;
- census and probability-method declarations structurally pass the generalization rule without being described as representative proof;
- external specs with declared member/weight evidence require reconstructable supplied data;
- partial, contradictory, unsupported-method, and closed-schema-extra-field contracts block;
- absence of population metadata remains opt-in/no invented sampling semantics;
- machine-readable profile/documentation parity moves from 83 to 87 rules.

Important policy boundary:
- A passing population contract is scope/provenance, not representativeness certification.
- Sampling-method labels are declarations; chart-contract does not prove the method was executed correctly.
- Positive finite weights do not prove calibration, inverse-probability correctness, design effects, or variance estimation.
- V1 does not infer sample size from aggregate chart rows.
- V1 does not infer population-generalizing intent from arbitrary prose; only the bounded explicit sampling phrases above trigger missing-contract review.

Remaining risks:
- Declared population and sampling-method strings can be consistently wrong.
- Member-count reconstruction is available only when evidence is truly one sampled unit per row.
- V1 does not validate sampling frames, inclusion probabilities, response mechanisms, or survey design.
- V1 does not certify probability samples as unbiased or representative.
- Weight-field checks are structural only and do not validate statistical use of weights.
- Adding four new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #27 if explicit sample/census scope and bounded generalization review semantics are desired.
- Keep confidence intervals, design effects, nonresponse adjustment, and formal sampling inference as separate future work.

2026-10-15 - Add measurement-unit conversion contracts

Environment:
- Branch: `agent/unit-conversion-contract`
- Base: `main` at `7be4fea88dec1c55d1693e2d61cc00ecf154b558`
- Pull request: #26 (`feat: audit measurement unit conversions`)
- Code-bearing GitHub Actions CI run #256 (`38755883263`) on head `bc434f7cd7b08f4cd5e98bc53970b0ae4c2b8215` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, comparison-set, and metric-definition traps -> PASSED
- new mixed-measurement-units CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept optional source/display unit-conversion metadata;
- unit-conversion semantics are opt-in and are never inferred from geography, field names, labels, or observed ranges;
- closed v1 metadata binds the shown quantitative metric to source unit, display unit, conversion kind, factor, and optional row-level source-unit identity;
- `identity` requires source unit == display unit, factor == 1.0, no conversion basis, and no separate source-value field;
- `scale` requires different source/display units, one finite positive factor, explicit conversion basis, and a preserved source-value field distinct from the displayed metric;
- fixed-scale audits recompute `display = source * factor` for every complete observation;
- source/display values must be jointly present or jointly null, numeric, and finite;
- first-party rendering refuses stale fixed-conversion arithmetic;
- optional `source_unit_basis_field` values must be complete, non-empty strings, use one common source-unit identity, and exactly match the contract;
- mixed USD/EUR row-level evidence fails `data.unit.source_basis`;
- external specs must bind `metric_field` to an encoded quantitative field and `display_unit` exactly to `usermeta.unit`;
- scale contracts without reconstructable evidence block;
- malformed/partial/extra-field contracts block;
- absence of unit-conversion metadata does not invent conversion semantics or downgrade an artifact;
- machine-readable profile/documentation parity moves from 80 to 83 rules.

Important policy boundary:
- chart-contract never fetches FX rates or chooses conversion factors.
- V1 supports identity and one fixed multiplicative factor only.
- No silent data mutation, time-varying factors, inflation adjustment, or affine/offset conversions are performed.
- Matching arithmetic proves the declared factor reproduces supplied values, not that the factor or external conversion basis is economically/scientifically appropriate.

Remaining risks:
- A consistently mislabeled source-unit field can still be wrong.
- Fixed-factor arithmetic uses floating-point tolerance rather than exact decimal accounting.
- V1 cannot represent row-varying FX or historically varying conversion rates.
- V1 cannot represent affine conversions such as Celsius/Fahrenheit.
- Conversion-basis text is descriptive metadata and is not externally authenticated.
- Adding three new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #26 if fixed multiplicative conversion scope and exact unit-identity semantics are desired.
- Keep time-varying FX, inflation adjustment, affine conversions, and unit alias normalization as separate future contracts.

2026-10-13 - Add metric-definition identity contracts

Environment:
- Branch: `agent/metric-definition-identity`
- Base: `main` at `43f2a814dfdab06837a75e02631b8c2dc1981f46`
- Pull request: #25 (`feat: audit metric definition identity`)
- Code-bearing GitHub Actions CI run #253 (`38471520287`) on head `913b3c72432203342e6874817ff7749e13dad53a` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, grain, and comparison-set traps -> PASSED
- new metric-definition-drift CLI trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept optional `metric_id`, `metric_definition`, `metric_version`, and `metric_basis_field`;
- metric-definition identity is opt-in and is never inferred from field names, titles, claims, units, sources, or observed values;
- once any metric-definition identity is declared, metric ID/definition/version are required together and must be non-empty strings;
- the closed version-1 contract binds identity to the shown quantitative metric field;
- first-party specs preserve `usermeta.metric_definition_contract`;
- external specs must bind the declared metric field to an encoded quantitative field;
- an optional `metric_basis_field` requires reconstructable evidence;
- row-level basis values must be non-null, non-empty strings, use one common version, and exactly match the declared metric version;
- mixed `v1` / `v2` evidence fails `data.metric.definition_basis`;
- uniform row versions that disagree with the declared contract also block;
- missing/null basis fields block when row-level version evidence is declared;
- contracts without a basis field remain metadata identity only and do not fabricate row-level proof;
- closed-schema extra fields and partial declarations block;
- machine-readable profile/documentation parity moves from 78 to 80 rules.

Important policy boundary:
- A passing metric-definition contract establishes declared identity consistency only.
- It does not prove the business definition is analytically correct or that upstream SQL/Python implemented it.
- Version labels are treated as exact semantic identities; chart-contract does not decide whether a version change is materially important.
- Absence of metric-definition metadata does not downgrade an artifact because v1 refuses to invent catalog semantics.

Remaining risks:
- Version strings are user-supplied identity labels; a dishonest or stale label can still be consistently wrong.
- V1 checks one row-level version field rather than independently hashing executable metric logic or SQL.
- Definition text is preserved exactly but not parsed for semantic equivalence.
- Upstream implementation drift within the same version label remains outside this contract.
- Adding two new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #25 if the opt-in metric-catalog boundary and exact row-version identity semantics are desired.
- Keep executable metric lineage, definition hashing, and cross-version compatibility judgments as separate future work.

2026-10-12 - Add comparison-set completeness contracts

Environment:
- Branch: `agent/comparison-set-completeness`
- Base: `main` at `0d18992587cdffc5f707e6aff6fe3e34c0007e78`
- Pull request: #24 (`feat: audit comparison-set completeness`)
- Code-bearing GitHub Actions CI run #250 (`38331339815`) on head `1631607c3227e205a4ee60e21f42ab125da821c2` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- existing CLI verdict, diagnostic, transform, coverage, lineage, rank, ratio, comparison, time-window, and grain traps -> PASSED
- new majority-omitted metric-mass REVIEW trap -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- truncated first-party ranks can declare `omitted_behavior="exclude"` or `"aggregate_other"`;
- missing omitted behavior on a genuinely truncated rank produces `contract.rank.comparison_set=WARN`;
- stale omitted behavior on an untruncated rank fails;
- comparison-set receipts reconcile eligible/selected/omitted category counts and metric totals;
- non-negative eligible metrics expose selected and omitted metric shares;
- explicit exclusion WARNs when omitted categories contain at least 50% of eligible metric mass;
- metrics with negative values or non-positive totals surface review because a normalized mass share is not meaningful;
- aggregate-Other preserves full source rows, calculates selected-vs-Other membership, explicitly sums omitted metric values, and pins Other after ranked categories;
- Other is treated as a completeness summary rather than another analytical rank;
- first-party aggregate-Other transforms are independently transform-declared and lineage-bound;
- `other_metric_value` must equal the recomputed omitted metric total;
- Other labels cannot collide with an eligible source category;
- aggregate-Other blocks percent/rate/ratio metrics rather than summing non-additive ratio-like values;
- comparison-set receipt tampering and Other-transform tampering block even when generic transform lineage is refreshed;
- existing rank top-N, tie, filter, full-source preservation, and sort semantics remain intact;
- machine-readable profile/documentation parity moves from 75 to 78 rules.

Important policy boundary:
- The 50% omitted-mass threshold is a deterministic human-review heuristic, not a universal business-materiality threshold.
- Explicit `aggregate_other` chooses sum semantics; matching arithmetic does not prove the metric is substantively additive.
- A passing comparison-set contract proves completeness accounting against supplied evidence, not that top-N is the right visualization or that the external population is complete.

Remaining risks:
- Metric-mass shares use numeric sums and are not intended as exact decimal-accounting receipts for arbitrary high-precision financial values.
- Negative-valued comparison sets cannot produce a normalized share and therefore require review rather than a misleading percentage.
- Version 1 supports one fixed additive Other operation (`sum`) and one summary bucket.
- The Other transform rewrites the category/metric fields inside Vega-Lite; current structural auditing covers the exact first-party transform shape but does not execute arbitrary external expressions.
- Adding three new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #24 if explicit omit-vs-Other behavior and the 50% review threshold match the intended policy.
- Keep weighted/non-additive long-tail summaries or configurable materiality thresholds as separate future contracts.

2026-10-10 - Add aggregation grain contracts

Environment:
- Branch: `agent/aggregation-grain-contract`
- Base: `main` at `e088486eb3414567a2892af35c2307bc814156db`
- Pull request: #23 (`feat: add aggregation grain contracts`)
- Code-bearing GitHub Actions CI run #247 (`38097803031`) on head `e1b8a8ce5d728ba0c2f3ded4871d21920c12d264` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, transform, evidence-coverage, stale-lineage, wrong-rank-top-N, mixed-denominator, percent-vs-percentage-points, full-month-vs-MTD, and join-fanout-grain trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept optional `grain_fields=[...]`;
- declared source-grain fields must exist, be non-null, and uniquely identify every supplied row;
- duplicate source-grain keys fail `data.grain.unique` rather than being silently deduplicated or aggregated;
- repeated displayed-grain keys without source-grain metadata produce REVIEW;
- first-party v1 performs no implicit aggregation: a finer source grain mapping many-to-one onto the displayed grain blocks and rendering refuses;
- external specs may declare one supported encoding-level aggregate operation together with closed v1 source/output grain metadata;
- supported v1 reducers are sum, mean, median, min, max, count, and distinct;
- declared aggregation must exactly match the final encoding-level aggregate;
- grain metadata records source row count, unique source-grain count, and output group count, all recomputed during spec audit;
- stale count receipts, output-grain drift, aggregation-op drift, duplicate source grain, and missing evidence block;
- aggregate transforms remain independently covered by transform inventory, declaration, and lineage receipts;
- binned histogram count aggregation is excluded from this business-grain policy;
- the `join_fanout_grain` trap proves a fully transform-declared and lineage-bound `sum(revenue)` still blocks when `account_id + month` source grain is duplicated;
- machine-readable profile/documentation parity moves from 72 to 75 rules.

Remaining risks:
- Grain declarations are semantic row identity, not proof that the chosen business key is correct.
- Duplicate-free declared grain does not prove upstream joins are complete or entity resolution is correct.
- Version 1 supports only one encoding-level aggregate metric operation for external grain reconstruction; explicit transform-array aggregates and multiple aggregate measures remain out of scope.
- A matching aggregate declaration does not prove sum/mean/etc. is analytically appropriate.
- First-party charts intentionally require upstream aggregation rather than performing it.
- The contract can verify supplied pre-aggregation evidence only; it cannot attest to aggregation that occurred before the supplied rows were produced.
- Adding three new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #23 if the no-implicit-first-party-aggregation boundary and one-aggregate external v1 scope are desired.
- Keep composite aggregation plans, multiple metric reducers, and upstream join provenance as separate future work.

2026-10-08 - Add time-window comparability contracts

Environment:
- Branch: `agent/time-window-comparability`
- Base: `main` at `ca2c7fd7d56409753859035010d2b16795ab015c`
- Pull request: #22 (`feat: audit time-window comparability`)
- Initial GitHub Actions CI run #243 (`37796909018`) -> FAILED on three legacy comparison READY tests that used temporal `2025`/`2026` selectors without explicit period metadata
- Corrected code-bearing GitHub Actions CI run #244 (`37797073709`) on head `ad2d51f209207efae40c501b5bcc06f8f56e5738` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, transform, coverage, stale-lineage, wrong-rank-top-N, mixed-denominator, percent-vs-percentage-points, and full-month-vs-MTD trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- trend/compare baseline comparisons can declare calendar or rolling window semantics with exact ISO start/end boundaries and completeness flags;
- calendar windows require explicit day/week/month/quarter/year granularity; rolling windows require no calendar granularity;
- complete calendar windows must span one full declared period;
- temporal baseline comparisons without time-window metadata produce `contract.time_window.period=WARN` / REVIEW rather than inferred MTD/full-period semantics;
- a time-window contract without an explicit comparison contract blocks;
- complete-vs-incomplete periods fail `data.time_window.completeness`;
- two incomplete periods warn for human review;
- equal rolling durations pass and unequal rolling durations fail;
- unequal calendar durations warn rather than fail because legitimate complete months/quarters can differ in day count;
- no automatic prorating or normalization is performed;
- first-party specs preserve closed v1 `time_window_contract` metadata with inclusive `baseline_days` / `target_days` receipts;
- spec re-audits recompute day counts and block stale receipts;
- legacy comparison fixtures using year selectors were upgraded to explicit complete 2025/2026 calendar-year windows rather than suppressing the new temporal warning;
- machine-readable profile/documentation parity moves from 69 to 72 rules.

CI correction note:
- Run #243 exposed three #21 tests that still claimed READY while comparing date-like year selectors without period-window semantics.
- The shared first-party comparison helper and external comparison fixture now declare complete 2025 and 2026 calendar years.
- This preserves the new rule: a temporal baseline is incomplete as an analytical contract until the exposure periods are explicit.
- Run #244 then passed the complete matrix.

Remaining risks:
- Completeness is declared metadata; chart-contract does not prove upstream ingestion actually finished.
- Calendar-week validation checks a seven-day complete span but does not impose locale-specific Monday/Sunday week conventions.
- Business-day counts, holidays, seasonality, and cohort composition are outside v1.
- Unequal calendar durations warn regardless of whether the metric is a total, average, or rate; v1 does not infer exposure sensitivity from metric semantics.
- Inclusive-day receipts are structural period evidence, not data freshness attestation.
- Adding three rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #22 if the calendar-vs-rolling and completeness severity boundaries are desired.
- Keep business-day calendars, seasonality checks, and metric-specific exposure normalization as separate future contracts.

2026-10-07 - Add comparison baseline contracts

Environment:
- Branch: `agent/comparison-baseline-contract`
- Base: `main` at `bffef92074de321e286a346f57e59f44e4559360`
- Pull request: #21 (`feat: add comparison baseline contracts`)
- Initial GitHub Actions CI run #239 (`37664260545`) -> FAILED in the CLI trap because CSV evidence inferred numeric period selectors while the fixture contract used string selector values
- Corrected code-bearing GitHub Actions CI run #240 (`37664376592`) on head `ff899ed89d4a57c5e31ca893552a1bffcd83fae2` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, transform, coverage, stale-lineage, wrong-rank-top-N, mixed-denominator, and percent-vs-percentage-points trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- `trend` and `compare` accept explicit baseline field/value, target value, change type, and declared change;
- supported change modes are `absolute`, `percentage_points`, `percent_change`, and `ratio`;
- baseline and target selectors must be distinct and each resolve to exactly one supplied row;
- first-party baseline fields must be visible `x` or `group` dimensions;
- percent change and ratio block on a zero baseline;
- percentage-point change requires explicit percent unit semantics plus supported value representation;
- first-party specs preserve closed v1 comparison contracts including observed baseline/target metric values and recomputed change receipts;
- stale receipt values or declared arithmetic drift block on spec re-audit;
- first-party rendering refuses to stamp a comparison contract whose declared change disagrees with recomputation;
- explicit numeric claim phrases for percent, percentage points, and ratio multipliers must match the contract's type and value;
- `40% -> 60%` correctly distinguishes +20 percentage points from +50% relative change;
- explicit numeric change wording without a comparison contract produces REVIEW rather than inferred baseline semantics;
- selector value types are exact: v1 does not silently coerce string `"2025"` to integer `2025`;
- machine-readable profile/documentation parity moves from 65 to 69 rules.

CI correction note:
- Run #239 showed the CLI CSV parser inferred the `period` column as integers while the adversarial fixture declared string selectors.
- The contract intentionally treats selector identity as typed evidence rather than coercing strings/numbers to make a match.
- The fixture was corrected to use numeric selector values; production comparison semantics were unchanged.
- Run #240 then passed the complete matrix.

Remaining risks:
- Exact claim-number parity does not model arbitrary display rounding; v1 expects the explicit numeric claim phrase to match the declared value.
- General comparative prose such as “improved versus last year” is not parsed into a change mode.
- One-field selectors intentionally do not model composite keys; grouped comparisons with multiple rows per selector must use a future richer selector contract rather than silent aggregation.
- Float-based arithmetic is deterministic for supported numeric evidence but is not a decimal-accounting engine.
- A passing baseline contract proves arithmetic reproducibility against supplied evidence, not baseline appropriateness, causal comparability, seasonality control, or cohort stability.
- Adding four new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #21 if the v1 one-field selector and exact claim-number semantics are desired.
- Keep composite selectors, explicit rounding contracts, and richer time-window comparability as separate future work.

2026-10-06 - Add denominator and cohort contracts

Environment:
- Branch: `agent/denominator-cohort-contract`
- Base: `main` at `f8dc6151453053ad193fa255d4b5d8655b4ccb1d`
- Pull request: #20 (`feat: add denominator and cohort contracts`)
- Initial final-slice GitHub Actions CI run #230 (`37474791931`) -> FAILED on five legacy READY fixtures that used `rate` / `conversion rate` without denominator identity
- Corrected code-bearing GitHub Actions CI run #236 (`37475378812`) on head `2fb9889dd3c65a25ed1127f02cd8fd2de8746bc9` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, transform, evidence-coverage, stale-lineage, wrong-rank-top-N, and mixed-denominator traps -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- first-party `trend`, `rank`, and `compare` accept explicit `numerator`, `denominator`, optional `cohort`, and optional `denominator_basis_field`;
- ratio-like units include percent/percentage/`%`, `rate`, `ratio`, and units ending in ` rate` or ` ratio`;
- missing numerator/denominator identity on a ratio-like metric produces `contract.ratio.denominator=WARN` / REVIEW;
- partial, malformed, extra-field, unsupported-version, blank-identity, or shown-metric-binding drift produces FAIL/BLOCK;
- explicit ratio contracts can define semantics for nonstandard units that the unit-name heuristic does not recognize;
- first-party specs preserve the closed version-1 ratio contract in `usermeta.ratio_contract`;
- denominator-basis fields must exist, contain no null/blank/non-string identities, use one identity across supplied rows, and exactly match the declared denominator;
- mixed denominator meanings such as `visitors` versus `signups` block even when the displayed metric label is identical;
- denominator-basis identity is semantic identity, not denominator magnitude;
- cohort metadata is preserved descriptively but not parsed as proof of population membership;
- percent `value_representation` and ratio denominator semantics remain separate contracts;
- distribution intents do not inherit the first-party v1 denominator requirement or emit first-party ratio metadata;
- machine-readable profile/documentation parity moves from 63 to 65 rules.

CI correction note:
- Run #230 exposed five fixtures that claimed `READY` while using `conversion rate` / `rate` with no denominator semantics.
- Those fixtures were upgraded to declare real numerator/denominator identities rather than weakening the new rule.
- The correction included the pass-only chart audit, embedded-claim spec audit, and shared CLI READY fixture.
- Run #236 then passed the complete matrix, including the installed-CLI `mixed_denominator_basis` trap.

Remaining risks:
- Ratio contracts are semantic metadata, not arithmetic replay: passing does not prove the displayed metric equals numerator divided by denominator.
- A matching denominator-basis field does not prove source rows actually belong to the declared denominator population or cohort.
- Unit-name detection is intentionally bounded; unrecognized ratio-like units require explicit contract metadata rather than inference.
- Version 1 applies first-party enforcement only to `trend`, `rank`, and `compare`; distribution intents remain out of scope.
- Cohort prose is preserved but not normalized, parsed, or compared semantically.
- Adding two new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current policy identity.

Next safest task:
- Confirm the final VERIFY/HANDOFF head remains green.
- Review and merge PR #20 if the version-1 denominator/cohort schema and REVIEW-vs-BLOCK boundary are desired.
- Keep arithmetic recomputation, denominator counts, and richer cohort equivalence as separate future contracts.

2026-10-05 - Harden rank and top-N contracts

Environment:
- Branch: `agent/rank-topn-contract`
- Base: `main` at `9e9ec644fbe60ca941e8712de7b41e98ce497944`
- Pull request: #19 (`feat: harden rank and top-N contracts`)
- Initial GitHub Actions CI run #222 (`37378919342`) -> FAILED on one stale rank-rendering regression that expected Vega shorthand `sort="-x"`
- Follow-up GitHub Actions CI run #223 (`37379008106`) on code-bearing head `f4110be16eda85b6ac94d0aeda80e86f5e8fba46` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, transform, coverage, stale-lineage, and wrong-rank-top-N trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- `Chart.rank(..., top_n=N)` accepts only `None` or positive integers;
- rank evidence blocks duplicate non-null categories instead of silently aggregating them;
- first-party rank ordering is deterministic metric-descending with category identity used only to stabilize exact ties;
- ordering compares original numeric values directly and preserves large-integer precision;
- top-N cutoffs include all categories tied at the boundary and surface REVIEW when displayed count exceeds N;
- readability uses displayed category count rather than the untruncated source count;
- first-party rank specs declare a closed v1 `rank_contract` with eligible/displayed/omitted counts;
- first-party top-N specs preserve full supplied source rows and apply one bounded category `oneOf` filter;
- that filter is covered independently by transform declaration + transform-lineage receipt checks;
- opt-in rank spec audits reproduce expected counts, selected category set, and exact visual category order from full supplied evidence;
- stale/tampered sort order, selected-set filters, duplicate categories, malformed/missing rank contracts, and count drift block;
- machine-readable profile/documentation parity moves from 58 to 63 rules.

CI correction note:
- Run #222 exposed `tests/test_chart_intents.py::test_rank_chart_declares_sort`, which asserted the previous Vega shorthand `sort="-x"`.
- The production output intentionally changed to an explicit ordered category list so later audits can verify exact visual rank order and tie stabilization.
- The regression expectation was updated to assert the stronger category order plus rank metadata.
- Run #223 then passed the complete matrix.

Remaining risks:
- A passing rank contract proves reproducibility against supplied evidence, not that the supplied external population is complete.
- Top-N remains a presentation choice; the audit does not establish that truncation is analytically preferable.
- Equal metric values remain analytically tied even though deterministic category ordering stabilizes their visual placement.
- The bounded first-party top-N filter is intentionally narrow; arbitrary external ranking transforms remain outside the rank-specific reconstruction path.
- Missing category/metric rows are handled separately by evidence-coverage rules and are not counted as intentional top-N omissions.
- Adding five new rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for current profile identity.

Next safest task:
- Confirm the final documentation/proof-artifact head remains green.
- Review and merge PR #19 if the v1 rank contract and tie-inclusive cutoff policy are desired.
- Keep richer ranking policies such as user-specified secondary analytical tiebreak fields as separate future work.

2026-10-03 - Add transform lineage receipts

Environment:
- Branch: `agent/transform-lineage-receipts`
- Base: `main` at `0a76d4c53c4f1d6206d5415d28bb1484eff9a464`
- Pull request: #18 (`feat: add transform lineage receipts`)
- Initial GitHub Actions CI run #217 (`37160736462`) -> FAILED on one first-party violin lineage expectation
- Follow-up GitHub Actions CI run #218 (`37160779607`) on code-bearing head `eaf70a7f74917c3f0f8f408b7678deeb4f3a85bc` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, undeclared-transform, low-evidence-coverage, and stale-lineage trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- public `build_transform_lineage(spec)` emits deterministic version-1 occurrence receipts;
- explicit transform-array receipts hash the complete canonical transform object;
- encoding-level aggregate/bin/stack/timeUnit receipts bind source field plus operator configuration;
- transform-object mapping key order does not change `operation_sha256`;
- receipts include exact transform location and bounded sorted input/output field lineage;
- calculate expressions recover `datum.field` and `datum["field"]` references without executing them;
- missing lineage on an auditable transformed spec blocks;
- malformed receipt schemas/hashes block;
- same-kind payload edits invalidate existing receipts and block;
- stale receipts after transform removal block;
- first-party histogram/violin specs stamp lineage after Altair emits the final transform structure;
- first-party receipt metadata exactly reproduces `build_transform_lineage(spec)`;
- machine-readable profile/documentation parity moves from 57 to 58 rules.

CI correction note:
- Run #217 showed that Altair's ungrouped violin renderer emits an internal `_distribution` grouping field in the density transform.
- Because lineage receipts intentionally bind emitted structure, the receipt correctly reported `["_distribution", "amount"]` rather than only `["amount"]`.
- The regression expectation was updated to preserve renderer truth rather than strip the internal field.
- Run #218 then passed the complete matrix.

Remaining risks:
- Receipts are structural identity metadata, not execution traces or proof that arbitrary expressions produce correct values.
- Field lineage is bounded to structurally recoverable Vega-Lite syntax and may include renderer-generated fields.
- Expression field extraction intentionally covers explicit `datum.field` / bracket references rather than implementing the Vega expression language.
- Receipts do not attest upstream SQL/dbt/Python lineage or prove source data were created by the represented transform.
- Adding the rule intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for a current profile match.

Next safest task:
- Confirm the final documentation-only head remains green.
- Review and merge PR #18 if version-1 occurrence receipts and the public helper are the desired lineage contract.
- Keep transform execution/replay or upstream-system lineage attestation as separate future work.

2026-10-02 - Audit evidence coverage and missingness

Environment:
- Branch: `agent/evidence-coverage-audit`
- Base: `main` at `556e8f1df5bbbcf4b0d336b0d754383039f8bd33`
- Pull request: #17 (`feat: audit evidence coverage and missingness`)
- Initial GitHub Actions CI run #213 (`37053882710`) -> FAILED on the exact 20-percentage-point group threshold because floating-point subtraction produced a value infinitesimally below `0.20`
- Follow-up GitHub Actions CI run #214 (`37053969737`) on code-bearing head `8694d3a5b16d2f069ebdf5f186c05788eead8a55` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, undeclared-transform, and low-evidence-coverage trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- usable-row evidence coverage is computed over fields required by the visible chart/spec evidence;
- 90%+ usable rows PASS, 50%-<90% WARN/REVIEW, and below 50% FAIL/BLOCK;
- exactly 90% PASSes and exactly 50% WARNs;
- a 4/10 complete-row chart blocks through `data.coverage.usable_rows`;
- tooltip-only null fields do not lower the visible-evidence coverage denominator;
- absent required encoded fields remain owned by `data.encoding.fields` rather than producing a fabricated coverage percentage;
- grouped evidence uses only groups with at least five source rows and requires at least two eligible groups;
- a group-coverage gap of exactly 20 percentage points WARNs after the floating-point boundary fix;
- balanced group missingness PASSes;
- group values are not emitted in the portable finding message; only the coverage range, eligible group count, and grouping field are reported;
- infinity is not silently reclassified as missingness;
- machine-readable profile/documentation parity moves from 55 to 57 rules.

CI correction note:
- Run #213 exposed that `1.0 - 0.8` can be represented slightly below `0.20`, which incorrectly made the public 20-point boundary PASS.
- The comparison now applies a tiny numeric tolerance while preserving the exact documented threshold.
- Run #214 passed the complete matrix.

Remaining risks:
- Coverage is complete-case visibility only; it does not classify MCAR/MAR/MNAR, prove representativeness, or establish that retained rows are unbiased.
- A group-coverage warning does not prove that missingness caused an observed group difference.
- Coverage does not execute arbitrary Vega-Lite transforms or reconstruct unavailable derived fields.
- Empty strings and infinities are not treated as nulls by this rule; separate type/data-quality checks remain responsible for those semantics.
- Adding the two rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for a current profile match.

Next safest task:
- Confirm the final documentation-only head remains green.
- Review and merge PR #17 if the 90% / 50% / 20-point thresholds are the desired deterministic contract.
- Keep imputation, missingness-mechanism inference, and richer evidence-population lineage as separate future work.

2026-10-01 - Audit Vega-Lite transform contracts

Environment:
- Branch: `agent/audit-vega-transforms`
- Base: `main` at `8435a29cb09e47275bdad2e5af46eb34f61fc919`
- Pull request: #16 (`feat: audit Vega-Lite transform contracts`)
- Initial GitHub Actions CI run #208 (`36938360165`) -> FAILED on one stale exact-metadata regression expectation
- Follow-up GitHub Actions CI run #209 (`36938459089`) on code-bearing head `13871a589c60e7f25d2a4156c3bfb603be0ab283` -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict, statistical diagnostic, and undeclared-transform trap checks -> PASSED
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI/report verification smoke -> PASSED

Verified behavior:
- explicit Vega-Lite transform arrays are inventoried recursively through layered/concatenated/faceted specs;
- encoding-level `aggregate`, `bin`, `stack`, and `timeUnit` semantics are inventoried, including supported shorthand;
- each detected occurrence emits `transform.inventory` with the exact spec location;
- malformed transform entries that cannot be classified as exactly one supported operator block;
- density transforms using an `extent` parameter are classified as density rather than falsely treated as two operators;
- `usermeta.transform_contract.declared` must exactly match the unique detected transform kinds;
- hidden, stale, malformed, duplicate, or incomplete transform declarations block;
- first-party histogram specs declare `aggregate` + `bin`;
- first-party violin specs declare `density`;
- the runnable hidden-filter CLI trap blocks and exposes both inventory and declaration findings;
- machine-readable profile/documentation parity moves from 53 to 55 rules.

CI correction note:
- Run #208 exposed `tests/test_hidden_regressions.py::test_generated_spec_preserves_audit_metadata`, which asserted the complete histogram `usermeta` mapping before transform metadata existed.
- The production output was correct; the regression expectation was updated to include `transform_contract={"declared": ["aggregate", "bin"]}`.
- Run #209 then passed the complete matrix.

Remaining risks:
- Transform inventory is structural only and does not execute `calculate`, `filter`, `window`, lookup, regression/loess, or other arbitrary transform semantics.
- A matching declaration does not prove analytical appropriateness, user consent, correct upstream preprocessing, or correct derived values.
- Encoded fields produced only by arbitrary transforms may still fail independent raw-data field checks when chart-contract cannot deterministically reconstruct them.
- The bounded operator list follows explicit Vega-Lite transform structure; future Vega-Lite operators require an intentional profile update rather than silent acceptance.
- Adding the two rules intentionally changes `audit-profile-semantics-v1`; older schema-0.4 reports require re-audit for a current profile match.

Next safest task:
- Confirm the final documentation-only head remains green.
- Review and merge PR #16 if exact transform-kind declaration is the desired external-spec contract.
- Keep transform execution/replay and broader lineage receipts as separate future work.

2026-09-30 - Make percent value representation explicit

Environment:
- Branch: `agent/percent-representation-contract`
- Base: `main` at `0ef60fb788c5ad4a24878c06905424e65a15be61`
- Pull request: #15 (`feat: make percent value representation explicit`)
- GitHub Actions CI run #205 (`36785086891`) -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- CLI verdict and statistical diagnostic trap checks -> PASSED on every Python lane
- build + distribution inspection -> PASSED
- isolated wheel installation and installed CLI smoke -> PASSED

Verified behavior:
- quantitative first-party chart constructors accept `value_representation`;
- explicit percent presentation supports `fraction` and `percentage_points`;
- missing percent representation emits `WARN` / `REVIEW`;
- malformed, unsupported, or representation-without-percent declarations emit `FAIL` / `BLOCK`;
- first-party fractional values use percent axis/tooltip formatting while chart data remain unchanged;
- first-party percentage-point values remain on their raw numeric scale;
- external fractional percent specs without percent formatting warn;
- external percentage-point specs using a fraction-scaling percent formatter block;
- percent-formatted external specs without representation warn;
- generic `rate` units are not treated as percent;
- machine-readable profile/documentation parity moves from 51 to 53 rules.

Remaining risks:
- Percent metadata cannot prove the upstream numerator, denominator, population, or aggregation is correct.
- The generic spec rule inspects explicit quantitative axis formatting; it does not reconstruct arbitrary formatting expressions or hidden preprocessing.
- `percentage_points` is a representation declaration, not evidence that a metric difference is statistically meaningful.
- Audit-profile semantic identity intentionally changes with the two new rules; older schema-0.4 reports require re-audit for a current profile match.

Next safest task:
- Review and merge PR #15 if the explicit representation names and REVIEW/BLOCK boundaries are desirable.
- Keep broader rate/ratio denominator semantics as a separate future contract rather than inferring them from percent behavior.

2026-09-29 - Harden durable report integrity and audit-policy identity

Environment:
- Branch: `agent/harden-report-integrity`
- Base: `main` at `38ac3b701615e01f345733baa0144d621c3a5325`
- Pull request: #14 (`feat: bind audit reports to result and policy identity`)
- GitHub Actions CI run #202 (`36641570160`) -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- source compilation / environment checks -> PASSED on every Python lane
- legacy CLI version/verdict smoke paths -> PASSED on every Python lane
- statistical diagnostic trap checks -> PASSED on every Python lane
- build + distribution inspection -> PASSED
- isolated wheel install -> PASSED
- installed CLI schema-0.4 report-shape and durable verification smoke -> PASSED

Verified behavior:
- bound reports serialize as schema `0.4`;
- `input_binding` continues to identify exact subject/data/claim/tool-version inputs;
- new `report_binding` identifies the input bundle, serialized audit result, and exact `audit-v0.2` semantic profile;
- edited findings or derived verdict metadata are rejected as internally inconsistent;
- audit-profile semantic drift is reported separately from live input drift and returns exit 1;
- post-audit in-memory finding mutation invalidates `matches_spec(...)` / `matches_chart(...)`;
- historical schema `0.3` artifacts require re-audit rather than synthetic backfill.

Remaining risks:
- SHA-256 bindings are deterministic drift/consistency receipts, not signatures, authorship proof, timestamp authority, or remote attestation.
- A writer who can deliberately alter the artifact can recompute a new internally consistent binding.
- Audit-profile identity describes declared policy semantics; it does not prove implementation correctness or scientific validity.

Next safest task:
- Review and merge PR #14 if the schema migration and explicit legacy-`0.3` boundary are desirable.
- Keep any future signing/attestation layer separate from the current deterministic content-identity contract.

2026-09-23 - Add rooted process-tree flowcharts

Environment:
- Branch: `agent/add-process-tree`
- Base: `main` at `6e179e2eaa70256c41e05580669964353543afc0`
- Local GitHub checkout attempt -> BLOCKED by environment DNS; no local/browser rendering claim is made
- Pull request: #13 (`feat: add audited process-tree flowcharts`)
- GitHub Actions CI run #199 (`35879021178`) -> PASSED
- Python 3.10, 3.11, 3.12, and 3.13 test lanes -> PASSED
- legacy CLI version/verdict smoke paths -> PASSED on every Python lane
- statistical diagnostic trap checks -> PASSED on every Python lane
- isolated wheel build/install and installed CLI/report-shape smoke -> PASSED

Implemented behavior:
- `Chart.process_tree()` accepts one row per node with declared node, parent, label, and optional branch columns
- deterministic validation requires unique non-null node IDs, non-empty labels, exactly one root, existing parent references, and an acyclic rooted structure
- deterministic top-down layout preserves sibling input order and renders elbow connectors, arrowheads, boxed nodes, and optional branch labels
- generated specs preserve `chart_contract_intent=process_tree` plus structural metadata for column roles, root, node count, edge count, maximum depth, and layout convention
- process-tree audit remains a rooted-tree contract rather than a general graph/flowchart engine
- machine-readable audit profile/documentation parity expands from 44 to 51 rules

Focused regression coverage:
- root/node/edge/depth structural summary
- top-down node depth and sibling order
- layered renderer mark contract and structural metadata
- valid tree -> READY
- duplicate node -> BLOCK
- unknown parent -> BLOCK
- multiple roots -> BLOCK
- cycle -> BLOCK
- structurally invalid tree refuses to render
- example execution writes a process-tree Vega-Lite spec

Remaining risks:
- visual appearance is exercised through Vega-Lite/Altair spec generation but has not been browser-inspected in this environment
- long labels and very wide trees can still pressure a fixed-size static chart; this slice does not add automatic text wrapping or a general layout engine
- rooted trees intentionally reject loops, multi-parent nodes, cross-links, and swimlanes

CI note:
- The first PR run passed without production or test fixes.
- Altair/Vega-Lite spec generation for the layered process-tree renderer passed the full repository suite.
- Browser-level pixel inspection remains unverified in this environment.

Next safest task:
- Review PR #13 and merge if the rooted-tree boundary and visual contract are acceptable.
- Keep loops, DAGs, swimlanes, and general graph layout as separate future work rather than broadening this intent.

2026-09-22 - Preserve exact claim identity in rendered specs

Environment:
- Branch: `agent/embed-audited-claim`
- Base: `main` at `e279b87dad8a0a8cb6b62ba2a8085648798134f7`
- Pull request: #12 (`feat: preserve exact claim identity in rendered specs`)
- GitHub Actions CI run #196 (`35791682346`) -> PASSED
- Python 3.10, 3.11, 3.12, 3.13 test lanes -> PASSED
- legacy CLI version/verdict smoke paths -> PASSED on every Python lane
- statistical diagnostic trap checks -> PASSED on every Python lane
- isolated wheel build/install and installed CLI/report-shape smoke -> PASSED

Implemented behavior:
- first-party Vega-Lite specs preserve the exact chart claim as `usermeta.claim`, independently of display title
- spec audits use the embedded claim when no explicit claim is supplied
- `contract.claim.consistency` FAILs when an explicit audit claim conflicts with an embedded claim
- legacy specs without `usermeta.claim` keep the existing explicit-claim audit behavior with no new consistency finding
- bound spec reports fingerprint the resolved claim actually audited
- saved-report verification resolves the embedded claim when no explicit claim is supplied
- claim metadata is excluded from decorative-term scanning so analytical prose cannot create chart-decoration warnings

Deterministic boundary:
- claim consistency is exact text identity after trimming outer whitespace; no semantic/NLP equivalence is attempted
- matching claim identity does not establish that the claim is true or supported
- no chart intent, renderer family, statistical threshold, scale policy, or READY / REVIEW / BLOCK mapping changes

Focused regression coverage:
- rendered claim survives a custom title
- embedded-only spec audits can reach READY
- conflicting embedded/explicit claims BLOCK
- saved embedded-claim reports verify without separately re-supplying the claim
- legacy explicit-only specs do not gain a consistency finding
- claim prose is not scanned as chart decoration
- machine-readable audit profile parity includes the new rule

Remaining risks:
- arbitrary external Vega-Lite specs are not required to embed a claim; explicit `--claim` remains supported
- exact string identity intentionally does not judge paraphrase equivalence
- generated historical proof specs are not bulk-regenerated in this slice to avoid unrelated Altair-version formatting churn

CI note:
- The first PR run exposed only three stale test expectations: two hard-coded 43-rule profile counts and one pre-claim `usermeta` equality assertion.
- Those expectations were updated to the intentional 44-rule/profile metadata contract; no production logic changed in response.
- The corrected run then passed in full.

Next safest task:
- Review PR #12 for the exact-identity boundary and merge if acceptable; keep percent-unit versus decimal-scale policy as a separate follow-up.

2026-07-12 - Harden diagnostic claim audits

Environment:
- Branch: `agent/diagnostic-claim-traps`
- Pull request: #5 (`feat: harden diagnostic claim audits`)
- Python: 3.12 on GitHub Actions Ubuntu runner

Commands and gates:
- `python -m pytest` -> PASSED (full repository suite)
- legacy CLI REVIEW smoke check -> PASSED
- legacy CLI BLOCK smoke check -> PASSED
- legacy warnings-as-errors smoke check -> PASSED
- `qq_heavy_tails` -> PASSED (`REVIEW`, `claim.qq.normality_support`)
- `qq_missing_reference_line` -> PASSED (`BLOCK`, `visual.qq.reference_line`)
- `residual_obvious_pattern` -> PASSED (`REVIEW`, `claim.residual.pattern_support`)
- `diagnostic_tiny_sample` -> PASSED (`BLOCK`, `data.residual.sample_size`)
- GitHub Actions CI run #155 -> PASSED

Changed areas:
- `src/chart_contract/statistical_audit.py`
- `src/chart_contract/audit.py`
- `src/chart_contract/renderers/altair.py`
- `tests/test_statistical_intents.py`
- `examples/traps/qq_heavy_tails.*`
- `examples/traps/qq_missing_reference_line.*`
- `examples/traps/residual_obvious_pattern.*`
- `examples/traps/diagnostic_tiny_sample.*`
- `examples/traps/README.md`
- `docs/DIAGNOSTIC_CLAIMS.md`
- `docs/AUDIT_RULES.md`
- `README.md`
- `.github/workflows/ci.yml`
- `CHANGELOG.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Verified behavior:
- first-party QQ specs require a supported fitted reference line
- severe QQ outer-tail departure warns against overconfident normality wording
- obvious monotonic or broad curved residual structure warns against “no pattern” claims
- fewer than five complete diagnostic observations block interpretation
- nonnumeric fitted values fail without entering residual correlation calculations
- statistical intent metadata is limited to QQ, ECDF, and residual specs, preserving older `usermeta` contracts

Deterministic boundaries:
- QQ tail warning: maximum outer-20% departure at least 0.8 sample standard deviations
- residual warning: absolute fitted/residual correlation at least 0.5 or ordered-thirds mean shift at least 1 residual standard deviation
- diagnostic sample gate: FAIL below 5, WARN for 5-19, PASS at 20+

Remaining risks:
- thresholds catch obvious tail, monotonic, and broad curved structure but do not exhaust heteroskedasticity, autocorrelation, leverage, or every model diagnostic failure
- QQ checks are visual-contract guardrails, not formal normality tests
- first-party statistical spec semantics require `usermeta.chart_contract_intent`

Next safest task:
- Review draft PR #5 and squash-merge if the thresholds and REVIEW-versus-BLOCK split are acceptable.

2026-07-12 - Add statistical diagnostic plots

Environment:
- Working directory: isolated statistical helper reconstruction plus GitHub branch publication
- Python: system Python with pandas and pytest for pure preparation helpers

Commands:
- `PYTHONPATH=src pytest -q tests/test_statistics.py` -> PASSED (`5 passed` in the local helper reconstruction)
- `python -m py_compile src/chart_contract/statistics.py src/chart_contract/statistical_audit.py src/chart_contract/chart.py src/chart_contract/renderers/altair.py` -> PASSED for locally available sources
- GitHub Actions CI -> PASSED (pytest and all three CLI gate smoke checks)

Changed files:
- `src/chart_contract/chart.py`
- `src/chart_contract/statistics.py`
- `src/chart_contract/statistical_audit.py`
- `src/chart_contract/renderers/altair.py`
- `tests/test_statistical_intents.py`
- `examples/statistical_diagnostics.py`
- `README.md`
- `docs/AUDIT_RULES.md`
- `ROADMAP.md`
- `CHANGELOG.md`
- `artifacts/SPEC.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Verified locally:
- normal-reference QQ points are ordered and include fitted reference endpoints
- grouped QQ preparation preserves group identity
- ECDF records start at zero and reach one for each group
- unsupported QQ reference distributions fail deterministically

Remaining risks:
- GitHub Actions exercised the Altair rendering paths and full repository suite successfully.
- The slice intentionally supports only a normal QQ reference distribution.

Next safest task:
- Review draft PR #4 and keep the normal-reference-only QQ boundary explicit before merge.

2026-07-11 - Close audit blind spots

Environment:
- Working directory: isolated reconstruction of the current `main` package sources
- Python: system Python with current pandas/Altair and pytest

Commands:
- `PYTHONPATH=src pytest -q tests/test_audit_spec.py tests/test_hidden_regressions.py` -> PASSED (`16 passed`)
- randomized malformed/spec-shape audit probe across 2,000 inputs -> PASSED (no exceptions)
- `python -m py_compile src/chart_contract/*.py src/chart_contract/renderers/*.py` -> PASSED
- GitHub Actions CI -> PASSED (pytest and all three CLI gate smoke checks)

Changed files:
- `src/chart_contract/audit.py`
- `src/chart_contract/contracts.py`
- `src/chart_contract/renderers/altair.py`
- `tests/test_audit_spec.py`
- `tests/test_hidden_regressions.py`
- `docs/AUDIT_RULES.md`
- `CHANGELOG.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Verified fixes:
- missing or non-numeric encoded fields now block spec audits, including shorthand encodings
- trend and distribution sample gates count complete/valid observations rather than raw rows
- the package's own layered trend specs receive trend completeness checks
- generated specs preserve audit metadata in `usermeta`
- numeric trend axes remain quantitatively spaced
- unsupported direct intents block before renderer failure
- data hashes and provenance text do not create false decoration warnings

Remaining risks:
- Layered spec inspection intentionally selects the first supported analytical layer rather than fully evaluating arbitrary multi-view composition.
- Browser-level visual rendering was not inspected in the isolated local reconstruction.

Next safest task:
- Review the draft PR diff and keep the PR in draft until the remaining layered-spec boundary is accepted.

2026-07-03 - Add distribution chart intents

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_distribution_intents.py -q` -> PASSED (`11 passed`)
- `./.venv/bin/python -m pytest tests/test_audit_spec.py -q` -> PASSED (`5 passed`)
- `./.venv/bin/python -m pytest tests/test_chart_intents.py -q` -> PASSED (`4 passed`)
- `./.venv/bin/python -m pytest -q` -> PASSED (`52 passed`)
- `./.venv/bin/python examples/distribution_charts.py` -> PASSED
- `./.venv/bin/python examples/bad_to_good_chart.py` -> PASSED
- `./.venv/bin/chart-contract --help` -> PASSED
- `git diff --check` -> PASSED

Changed files:
- `src/chart_contract/chart.py`
- `src/chart_contract/renderers/altair.py`
- `src/chart_contract/audit.py`
- `tests/test_distribution_intents.py`
- `tests/test_audit_spec.py`
- `tests/test_chart_intents.py`
- `examples/distribution_charts.py`
- `examples/output/histogram_chart.vl.json`
- `examples/output/boxplot_chart.vl.json`
- `examples/output/violin_chart.vl.json`
- `README.md`
- `docs/AUDIT_RULES.md`
- `ROADMAP.md`
- `artifacts/SPEC.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The example scripts rewrite tracked output artifacts, so the working tree will still show those diffs until they are reviewed or intentionally committed.
- The distribution preview is intentionally separate from the v0.1 scope, so any follow-up work should keep that boundary explicit.

Next safest task:
- Review the generated output artifacts and decide whether to commit or keep iterating on the distribution preview.

2026-06-22 - Document `--fail-on` in CLI guidance

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest` -> PASSED (`40 passed`)
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `docs/AGENT_INTEGRATION.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The new `--fail-on` note is documentation-only and intentionally avoids changing gate behavior.
- The working tree still has unrelated example-output drift from earlier runs.

Next safest task:
- Commit the docs cleanup and push it if the branch looks good.

2026-06-22 - Version/docs consistency cleanup

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_cli.py -q` -> PASSED (`12 passed`)
- `./.venv/bin/chart-contract --version` -> PASSED (`chart-contract 0.2.0`)
- `./.venv/bin/python -m pytest` -> PASSED (`40 passed`)
- `git diff --check` -> PASSED

Changed files:
- `src/chart_contract/cli.py`
- `README.md`
- `tests/test_cli.py`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The version fallback now matches the release version, but any future bump should update the shared fallback constant too.
- The working tree still has unrelated example-output drift from earlier runs.

Next safest task:
- Commit the cleanup and push it if the branch looks good.

2026-06-22 - Strengthen GitHub Actions CLI smoke checks

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/chart-contract audit spec examples/traps/too_many_pie_categories.vl.json --data examples/traps/too_many_pie_categories.csv --claim "$(cat examples/traps/too_many_pie_categories.claim.txt)"` wrapped in `set +e` / `test "$exit_code" -eq 1` -> PASSED (`BLOCK`, exit 1)
- `./.venv/bin/chart-contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)"` wrapped in `set +e` / `test "$exit_code" -eq 0` -> PASSED (`REVIEW`, exit 0)
- `./.venv/bin/chart-contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)" --warnings-as-errors` wrapped in `set +e` / `test "$exit_code" -ne 0` -> PASSED (`REVIEW`, exit 1)
- `./.venv/bin/python -m pytest` -> PASSED (`39 passed`)
- `git diff --check` -> PASSED

Changed files:
- `.github/workflows/ci.yml`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The workflow smoke checks depend on the trap fixtures remaining in sync with the audit semantics.
- The working tree still has unrelated example-output drift from earlier runs.

Next safest task:
- Commit the CI workflow update and push it if the branch looks good.

2026-06-22 - Fix single-point trend spec audits

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_audit_spec.py tests/test_cli_traps.py -q` -> PASSED (`7 passed`)
- `./.venv/bin/chart-contract audit spec examples/traps/single_point_trend.vl.json --data examples/traps/single_point_trend.csv --claim "$(cat examples/traps/single_point_trend.claim.txt)"` -> PASSED (`BLOCK`, exit 1, `data.trend.min_points`)
- `./.venv/bin/chart-contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)"` -> PASSED (`REVIEW`, exit 0, `data.trend.min_points` PASS)
- `./.venv/bin/python -m pytest` -> PASSED (`39 passed`)
- `git diff --check` -> PASSED

Changed files:
- `src/chart_contract/audit.py`
- `tests/test_audit_spec.py`
- `tests/test_cli_traps.py`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The release branch still has unrelated example-output drift in the working tree from earlier runs.
- The trend detection only covers simple line specs with explicit x and y encodings; that is intentional for the v0.2 gate.

Next safest task:
- Commit the trend-spec fix and push it if the branch looks good.

2026-06-22 - Prepare v0.2.0 release

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pip install -e ".[dev]"` -> PASSED (`chart-contract==0.2.0`)
- `./.venv/bin/chart-contract --version` -> PASSED (`chart-contract 0.2.0`)
- `./.venv/bin/python -m pytest` -> PASSED (`36 passed`)
- `./.venv/bin/python examples/bad_to_good_chart.py` -> PASSED
- `./.venv/bin/chart-contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)"` -> PASSED (`REVIEW`, exit 0)
- `git diff --check` -> PASSED

Changed files:
- `pyproject.toml`
- `CHANGELOG.md`
- `README.md`
- `ROADMAP.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The example script rewrites tracked output artifacts, so the working tree still contains unrelated example-output drift.
- The release prep does not add any new runtime behavior; it only packages and documents the v0.2.0 gate.

Next safest task:
- Commit the release prep and push it if the branch looks good.

2026-06-22 - Document v0.2 agent gate workflow

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pip install -e ".[dev]"` -> PASSED
- `./.venv/bin/python -m pytest` -> PASSED (`36 passed`)
- `./.venv/bin/chart-contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)"` -> PASSED (`REVIEW`, exit 0)
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `docs/AGENT_INTEGRATION.md`
- `ROADMAP.md`
- `.github/workflows/ci.yml`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The CI smoke step exercises a REVIEW trap, not a BLOCK trap; the pytest suite covers the BLOCK path.
- Existing example output files still have unrelated working-tree drift from earlier runs.

Next safest task:
- Push the docs/CI update and then move on to the next planned slice.

2026-06-22 - Add runnable CLI trap fixtures

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m chart_contract audit spec examples/traps/too_many_pie_categories.vl.json --data examples/traps/too_many_pie_categories.csv --claim "$(cat examples/traps/too_many_pie_categories.claim.txt)"` -> PASSED (`BLOCK`, exit 1, `visual.arc.category_count`)
- `./.venv/bin/python -m chart_contract audit spec examples/traps/causal_claim_missing_caveat.vl.json --data examples/traps/causal_claim_missing_caveat.csv --claim "$(cat examples/traps/causal_claim_missing_caveat.claim.txt)"` -> PASSED (`REVIEW`, exit 0, `claim.causal_support`)
- `./.venv/bin/python -m chart_contract audit spec examples/traps/single_point_trend.vl.json --data examples/traps/single_point_trend.csv --claim "$(cat examples/traps/single_point_trend.claim.txt)"` -> PASSED (`READY`, exit 0)
- `./.venv/bin/python -m pytest tests/test_cli_traps.py` -> PASSED (`2 passed`)
- `./.venv/bin/python -m pytest` -> PASSED (`36 passed`)
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `examples/traps/README.md`
- `examples/traps/too_many_pie_categories.vl.json`
- `examples/traps/too_many_pie_categories.csv`
- `examples/traps/too_many_pie_categories.claim.txt`
- `examples/traps/causal_claim_missing_caveat.vl.json`
- `examples/traps/causal_claim_missing_caveat.csv`
- `examples/traps/causal_claim_missing_caveat.claim.txt`
- `examples/traps/missing_source_or_unit.vl.json`
- `examples/traps/missing_source_or_unit.csv`
- `examples/traps/missing_source_or_unit.claim.txt`
- `examples/traps/single_point_trend.vl.json`
- `examples/traps/single_point_trend.csv`
- `examples/traps/single_point_trend.claim.txt`
- `tests/test_cli_traps.py`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The claim text still has to be passed explicitly on the CLI; the fixtures do not auto-wire claim files.
- The traps are synthetic and only exercise the current gate rules, not new semantics.

Next safest task:
- Add any remaining v0.2 gate documentation or proceed to the next planned slice.

2026-06-22 - CLI audit report outputs and exit codes

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_cli.py` -> PASSED (`11 passed`)
- `./.venv/bin/python -m pytest` -> PASSED (`34 passed`)
- `git diff --check` -> PASSED

Changed files:
- `src/chart_contract/cli.py`
- `tests/test_cli.py`
- `docs/AGENT_INTEGRATION.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The CLI does not auto-create output directories; file writes still require valid parent paths.
- Existing example output JSON/Markdown files still have unrelated working-tree drift from earlier runs.

Next safest task:
- Decide whether to keep this CLI slice focused or add copy-paste README examples for `--out` and `--markdown`.

2026-06-22 - Audit Vega-Lite specs from disk

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_cli.py` -> PASSED (`10 passed`)
- `./.venv/bin/python -m pytest` -> PASSED (`33 passed`)
- `git diff --check` -> PASSED

Changed files:
- `pyproject.toml`
- `src/chart_contract/cli.py`
- `src/chart_contract/__main__.py`
- `tests/test_cli.py`
- `tests/fixtures/cli/ready_chart.vl.json`
- `tests/fixtures/cli/review_chart.vl.json`
- `tests/fixtures/cli/bad_arc_chart.vl.json`
- `tests/fixtures/cli/segments.csv`
- `tests/fixtures/cli/segments.json`
- `docs/AGENT_INTEGRATION.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- `--out` and `--markdown` are still parsed but not wired to file output.
- Existing example output JSON/Markdown files still have unrelated working-tree drift from earlier pytest runs.

Next safest task:
- Wire `--out` and `--markdown` to write reports to disk, keeping stdout text output as the default.

2026-06-22 - Add CLI skeleton

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_cli.py` -> PASSED (`6 passed`)
- `./.venv/bin/python -m pytest` -> PASSED (`29 passed`)
- `git diff --check` -> PASSED

Changed files:
- `pyproject.toml`
- `src/chart_contract/cli.py`
- `src/chart_contract/__main__.py`
- `tests/test_cli.py`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The CLI still stubs out audit execution; it only parses the v0.2 surface for now.
- Example output JSON files still have unrelated pre-existing working-tree drift from earlier runs.

Next safest task:
- Implement the `chart-contract audit spec` execution path in one small slice, starting with disk-based spec loading.

2026-06-22 - Stabilize report serialization

Environment:
- Working directory: repo root

Commands:
- `./.venv/bin/python -m pytest tests/test_audit_report.py tests/test_audit_rules.py tests/test_import.py` -> PASSED (`17 passed`)
- `git diff --check` -> PASSED

Changed files:
- `src/chart_contract/audit.py`
- `tests/test_audit_report.py`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- Example output JSON files still have unrelated pre-existing working-tree drift from earlier runs.
- CLI output and exit-code behavior are still future work for the v0.2 gate slice.

Next safest task:
- Start the v0.2 CLI slice with disk-based spec loading and explicit claim input.

2026-06-22 - Define v0.2.0 agent gate scope

Environment:
- Working directory: repo root

Commands:
- `sed -n '1,260p' ROADMAP.md` -> PASSED
- `sed -n '1,220p' docs/AGENT_INTEGRATION.md` -> PASSED
- `git diff --check` -> PASSED

Changed files:
- `ROADMAP.md`
- `README.md`
- `docs/AGENT_INTEGRATION.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- The v0.2.0 gate is now explicit in docs, but the CLI itself is still future work.
- Exit-code mappings and fixture details remain to be implemented in code.

Next safest task:
- Implement the v0.2.0 CLI in one small slice at a time, starting with disk-based spec loading.

2026-06-19 - Suite reference cleanup for context-to-action-skills

Environment:
- Working directory: repo root

Commands:
- `grep -R "ai-business-skills\\|business-skills\\|ai business skills\\|context-to-action-skills" -n . --exclude-dir=.git --exclude-dir=__pycache__ --exclude="*.svg" --exclude="*.png" --exclude="*.gif" || true` -> PASSED; identified stale references in README.md, docs/SUITE_MAP.md, artifacts/VERIFY.md, docs/AGENT_WORKFLOW_CASE_STUDY.md, and generated metadata
- `grep -R "Part of the Suite\\|Companion Artifact\\|suite map\\|companion" -n README.md docs artifacts examples .github 2>/dev/null || true` -> PASSED
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `docs/SUITE_MAP.md`
- `docs/AGENT_WORKFLOW_CASE_STUDY.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- Historical verification entries still preserve the former repo name as an audit trail.
- Generated package metadata may still carry the old name until a dedicated build-artifact refresh is warranted.

Next safest task:
- Keep future suite-branding edits paired between the README and suite map so the positioning stays consistent.

2026-06-15 - Add README verdict usage note on main

Environment:
- Working directory: repo root

Commands:
- `grep -n "report.verdict\|READY means\|REVIEW means\|BLOCK means" README.md` -> PASSED
- `git diff -- README.md` -> PASSED
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Remaining risks:
- This is a README-only discoverability patch; no product behavior changed.

Next safest task:
- Keep future verdict-layer documentation updates small and explicit now that the feature is already merged.

2026-06-15 - Relocate verdict-layer planning artifacts

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- `python3 -m pytest` -> PASSED (`19 passed`, `213 warnings`)
- `python3 examples/bad_to_good_chart.py` -> PASSED
- `git diff --check` -> PASSED

Changed files:
- `artifacts/features/verdict-layer/README.md`
- `artifacts/features/verdict-layer/SPEC.md`
- `artifacts/features/verdict-layer/TODO.md`
- `artifacts/features/verdict-layer/VERIFY.md`
- `artifacts/features/verdict-layer/HANDOFF.md`
- `artifacts/features/verdict-layer/command-log.md`
- `artifacts/SPEC.md`
- `artifacts/TODO.md`
- `artifacts/HANDOFF.md`
- `artifacts/VERIFY.md`

Remaining risks:
- The feature artifact trail is now isolated, but the verdict surface is still not advertised in public docs.
- Altair/jsonschema deprecation warnings still appear during pytest, though tests pass.

Next safest task:
- Add one tiny public usage example for `report.verdict` after merge if discoverability matters more than branch cleanliness.

2026-06-10 - README hero image and dogfood note

Commands:
- `git diff --check` -> PASSED
- README relative link/image check -> PASSED

Changed files:
- `README.md`
- `artifacts/VERIFY.md`

Remaining risks:
- None for product behavior; this patch is README-only.

Next safest task:
- Tag v0.1.0 or move future work to v0.2.

2026-06-10 - Single-point trend audit fix

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- `python3 -m pytest` -> PASSED (`16 passed`)
- `python3 examples/bad_to_good_chart.py` -> PASSED
- `git diff --check` -> PASSED
- local-path grep checks -> PASSED with no tracked leaks found
- file-URL grep checks -> PASSED with no tracked leaks found
- one-row trend smoke check -> PASSED (`data.trend.min_points: FAIL`, `passed: False`)

Changed files:
- `src/chart_contract/audit.py`
- `tests/test_audit_rules.py`
- `artifacts/VERIFY.md`
- `artifacts/BUILD_MANIFEST.md`
- `artifacts/build_manifest.json`

Remaining risks:
- Percent-unit vs decimal-scale mismatch remains a v0.2 policy decision.
- `audit_spec()` remains intentionally experimental.

Next safest task:
- Declare v0.1 patched, then move future ergonomics work such as scaffold generation into v0.2.

2026-06-10 - Final v0.1 first-impression polish

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- `python3 -m pip install -e '.[dev]'` -> PASSED
- `python3 examples/bad_to_good_chart.py` -> PASSED; static SVG export succeeded
- `python3 -m pytest` -> PASSED (`14 passed`)
- `git diff --check` -> PASSED
- local-path grep check across public docs/source tree -> PASSED with no matches
- `grep -R file-URL -n README.md docs artifacts src tests examples || true` -> PASSED with no matches
- README link validation -> PASSED

Changed files:
- `README.md`
- `examples/bad_to_good_chart.py`
- `examples/output/bad_chart_audit.md`
- `examples/output/bad_chart_audit.json`
- `examples/output/bad_chart.svg`
- `examples/output/corrected_chart.svg`
- `examples/output/corrected_chart.vl.json`
- `pyproject.toml`
- `artifacts/BUILD_MANIFEST.md`
- `artifacts/build_manifest.json`
- `artifacts/VERIFY.md`

Remaining risks:
- Static SVG export is now committed, but browser-level rendering is still unverified.
- `audit_spec()` remains intentionally experimental.

Next safest task:
- Keep v0.1 scope fixed and only revisit renderer/export compatibility if dependency drift changes the demo outputs.

2026-06-10 - Proof artifact polish

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- `python3 -m pytest` -> PASSED (`14 passed`)
- `git diff --check` -> PASSED
- README/case-study/manifest link check -> PASSED
- Manifest verification count sync check -> PASSED

Changed files:
- `README.md`
- `docs/AGENT_WORKFLOW_CASE_STUDY.md`
- `artifacts/BUILD_MANIFEST.md`
- `artifacts/build_manifest.json`
- `artifacts/VERIFY.md`

Remaining risks:
- Visual verification remains limited to spec generation unless rendered chart export is added later.
- `audit_spec()` remains intentionally experimental.

Next safest task:
- Add the v0.2 CLI only after keeping v0.1 chart intents and renderer scope fixed.

2026-06-10 - Public path cleanup patch

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- local-path leak grep across public docs/source tree -> PASSED with no matches
- `python3 -m pip install -e '.[dev]'` -> PASSED
- `python3 examples/bad_to_good_chart.py` -> PASSED
- `python3 -m pytest` -> PASSED (`14 passed`)
- `git diff --check` -> PASSED

Changed files:
- `README.md`
- `docs/VISUAL_CONTRACT.md`
- `artifacts/VERIFY.md`

Deferred items:
- Rendered README screenshots remain deferred because the patch intentionally avoids heavyweight export dependencies.

Remaining risks:
- The generated editable-install metadata can still be recreated transiently by `pip install -e`, but the tracked docs and source files no longer contain local filesystem paths.

Next safest task:
- Commit and push this cleanup patch if you want it published, then consider whether to keep or remove the earlier public-facing polish patch from the branch history.

2026-06-10 - Public-facing polish patch

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Commands:
- `python3 -m pip install -e '.[dev]'` -> PASSED
- `python3 examples/bad_to_good_chart.py` -> PASSED
- `python3 -m pytest` -> PASSED (`14 passed`)
- `git diff --check` -> PASSED

Changed files:
- `pyproject.toml`
- `LICENSE`
- `ROADMAP.md`
- `README.md`
- `docs/VISUAL_CONTRACT.md`
- `src/chart_contract/audit.py`
- `tests/test_audit_rules.py`
- `.github/workflows/ci.yml`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`

Deferred items:
- Rendered README chart artifact export was not added because lightweight SVG/PNG export tooling is not currently installed, and this patch intentionally avoids heavy new dependencies.

Remaining risks:
- CI currently exercises one Python version (`3.11`) rather than a broader compatibility matrix.
- Altair-related deprecation warnings still appear in local pytest output.

Next safest task:
- Decide whether to commit and push this polish patch, then consider a small CI compatibility follow-up.

2026-06-10 - Build `chart-contract` v0.1

Environment:
- Working directory: repo root
- Python: `Python 3.12.4`

Scope freezes used:
- Slice 1: repo skeleton and planning artifacts
- Slice 2: core models, audit rules, and renderer
- Slice 3: examples, README, docs, and example execution coverage

Commands:
- `python3 -m pip install -e '.[dev]'` -> PASSED
  Note: pip reported an existing environment conflict warning for `spyder`/`ipython`, but the editable install completed successfully.
- `python3 -m pytest tests/test_import.py tests/test_audit_rules.py tests/test_chart_intents.py tests/test_audit_spec.py` -> PASSED (`10 passed`)
- `python3 -m pytest` -> PASSED (`11 passed`)
- `python3 examples/bad_to_good_chart.py` -> PASSED
- `python3 examples/trend_claim.py` -> PASSED
- `python3 examples/rank_claim.py` -> PASSED
- `python3 examples/compare_claim.py` -> PASSED
- `git diff --check` -> PASSED
- Structural validation inline Python check -> PASSED
  Checks: expected files exist, package imports, build manifests exist, README mentions `ai-engineering-skills`, README mentions `ai-business-skills`, README front-door intents remain `trend` / `rank` / `compare`

Changed files:
- `README.md`
- `AGENTS.md`
- `pyproject.toml`
- `src/chart_contract/__init__.py`
- `src/chart_contract/chart.py`
- `src/chart_contract/audit.py`
- `src/chart_contract/contracts.py`
- `src/chart_contract/renderers/__init__.py`
- `src/chart_contract/renderers/altair.py`
- `tests/test_import.py`
- `tests/test_audit_rules.py`
- `tests/test_chart_intents.py`
- `tests/test_audit_spec.py`
- `examples/bad_to_good_chart.py`
- `examples/trend_claim.py`
- `examples/rank_claim.py`
- `examples/compare_claim.py`
- `examples/output/corrected_chart.vl.json`
- `examples/output/trend_claim.vl.json`
- `examples/output/rank_claim.vl.json`
- `examples/output/compare_claim.vl.json`
- `docs/WHY.md`
- `docs/VISUAL_CONTRACT.md`
- `docs/DESIGN_PRINCIPLES.md`
- `docs/AGENT_WORKFLOW_CASE_STUDY.md`
- `artifacts/SPEC.md`
- `artifacts/PLAN.md`
- `artifacts/TODO.md`
- `artifacts/VERIFY.md`
- `artifacts/HANDOFF.md`
- `artifacts/CREATION_INVOCATIONS.md`
- `artifacts/BUILD_MANIFEST.md`
- `artifacts/build_manifest.json`

Not tested:
- Visual rendering in a browser beyond Vega-Lite/Altair spec generation
- CI matrix behavior across multiple Altair and pandas versions

Remaining risks:
- `audit_spec()` is intentionally experimental and limited to deterministic Vega-Lite-like checks.
- Altair emits deprecation warnings through current dependencies during tests, though all specs generated successfully.

Next safest task:
- Add CI coverage that pins and validates Altair/pandas compatibility while keeping the v0.1 scope fixed.
