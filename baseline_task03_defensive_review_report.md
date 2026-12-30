# Task 03 — Defensive Configuration Review Report

## 1. Executive summary

This simulated authorized practice exercise reviewed 24 fictional event records across three assets. Eleven records are marked `configuration_change`. The review groups these observations by asset and creates three asset-level defensive findings. Each finding is an **evidence-review requirement**, not a confirmed vulnerability: the supplied records do not include the actual configuration settings or before/after values needed to prove a weakness.

## 2. Scope and inputs

- Task 03 practice input: 24 records and six fields (`event_id`, `asset`, `service`, `severity`, `event_type`, `decision`).
- Data dictionary: identifies `event_id` as a synthetic identifier to preserve as text and describes the remaining fields.
- Task 02 baseline: `baseline_task02_log_analysis.csv`, joined using `event_id` to carry forward prior triage context.
- Task 01 baseline: `baseline_task01_asset_register.csv`, used only to cross-check the fictional asset identifiers.
- All supplied input files are preserved unchanged.

## 3. Dataset profile

| Metric | Result |
|---|---:|
| Source records | 24 |
| Distinct assets | 3 |
| Configuration-change observations | 11 |
| Other event types | 13 |

Asset distribution:

| Asset | All source events | Configuration-change events |
|---|---:|---:|
| LAB-01 | 8 | 4 |
| LAB-02 | 10 | 3 |
| LAB-03 | 6 | 4 |

The source event severity values among configuration-change observations are: high = 4, medium = 3, low = 4. These remain **source event severity** values and are not vulnerability ratings.

## 4. Review method

1. Validate required columns, non-empty required values, unique event IDs and the categorical values observed in the supplied practice data.
2. Join Task 02 triage status to Task 03 records by `event_id` as prior-task context only.
3. Select the 11 records whose `event_type` is `configuration_change`.
4. Group these observations by asset.
5. Record the observed fact, missing evidence, verification steps and defensive recommendations.
6. Do not infer a vulnerability from the event type, source severity or decision alone.

## 5. Defensive findings

Three asset-level findings are recorded in `defensive_findings.csv`:

- LAB-01: four configuration-change events require verification.
- LAB-02: three configuration-change events require verification.
- LAB-03: four configuration-change events require verification.

**Common finding:** the event log indicates that configuration-change activity occurred, but the supplied evidence does not show which setting changed, its prior and resulting values, who performed it, when it occurred, or whether it was approved. An unauthorized or insecure change could weaken an asset's security posture, but the actual risk cannot be determined from these records alone.

### Recommended defensive verification

For each related event, within the authorized local practice lab:

1. Obtain the relevant change ticket or approval record, if one exists.
2. Identify the exact configuration item and capture its before/after state.
3. Compare the effective setting with the lab's approved secure baseline.
4. Review relevant access control, authentication, service exposure and logging settings only when the supplied configuration item makes those checks applicable.
5. If an unauthorized or insecure setting is confirmed, document evidence, remediate through approved change control and verify the final state.

Do not make configuration changes based solely on this event metadata.

## 6. Validation

Three checks are recorded in `validation_results.csv`, `completed_validation_template.csv` and `evidence/validation_log.txt`:

- T01 normal input: accepts the supplied 24 records, 3 assets and 11 configuration-change observations.
- T02 empty input: rejects an empty input.
- T03 constraint violation: rejects a temporary synthetic row with an unsupported `event_type`. The synthetic row is used only for validation and is not added to the source file.

These tests validate data handling and reproducibility; they do not establish the security of any configuration.

## 7. Assumptions and limitations

- All records are fictional practice data.
- `configuration_change` is interpreted only as an event-type label indicating a recorded configuration-change event.
- `decision` is retained as supplied; the data dictionary does not define whether `allow`, `deny` or `review` represent approval, policy outcome or another workflow state.
- Task 02 triage labels are carried forward as context, not treated as proof that a configuration is secure or insecure.
- The `severity` field is source event severity, not a CVSS score or vulnerability rating.
- Actual configuration values, diffs, host details, actors, timestamps, approval records and validation results are not provided.
- No vulnerability is confirmed by this report.

## 8. Conclusion

The supplied configuration-change observations have been reviewed and grouped by asset. The main defensive outcome is three documented asset-level verification findings covering 11 events. To confirm or dismiss an actual weakness, the reviewer must inspect the corresponding configuration and change evidence in the authorized local lab.
