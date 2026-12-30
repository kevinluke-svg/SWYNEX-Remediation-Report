#!/usr/bin/env python3
"""Generate Task 04 remediation planning outputs from supplied fictional data."""
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input_practice-data.csv"
REQUIRED = ["event_id", "asset", "service", "severity", "event_type", "decision"]
ALLOWED = {
    "severity": {"low", "medium", "high"},
    "event_type": {"access_denied", "configuration_change", "login"},
    "service": {"Consultation", "Installation", "Repair"},
    "decision": {"allow", "deny", "review"},
}
PRIORITY = {"high": "P1 - review first", "medium": "P2 - review next", "low": "P3 - review after higher-severity events"}


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"No rows to write: {path.name}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def validate_rows(rows):
    if not rows:
        return False, "Rejected: input is empty or missing."
    missing_columns = [field for field in REQUIRED if field not in rows[0]]
    if missing_columns:
        return False, "Rejected: missing required columns: " + ", ".join(missing_columns)
    seen = set()
    for index, row in enumerate(rows, start=1):
        for field in REQUIRED:
            if not row.get(field, "").strip():
                return False, f"Rejected: blank required field {field} at row {index}."
        event_id = row["event_id"]
        if event_id in seen:
            return False, f"Rejected: duplicate event_id {event_id}."
        seen.add(event_id)
        for field, allowed in ALLOWED.items():
            if row[field] not in allowed:
                return False, f"Rejected: unsupported {field} value '{row[field]}'."
    config_count = sum(row["event_type"] == "configuration_change" for row in rows)
    asset_count = len({row["asset"] for row in rows})
    return True, f"Accepted: {len(rows)} records; {asset_count} assets; {config_count} configuration-change observations."


def main():
    rows = read_csv(INPUT)
    ok, normal_message = validate_rows(rows)
    if not ok:
        raise SystemExit(normal_message)

    config_rows = [row for row in rows if row["event_type"] == "configuration_change"]
    remediation, retest = [], []
    for row in sorted(config_rows, key=lambda item: ({"high": 0, "medium": 1, "low": 2}[item["severity"]], item["asset"], item["event_id"])):
        severity = row["severity"]
        rationale = f"Source event severity is {severity}; used only to sequence evidence review, not as a vulnerability rating."
        remediation.append({
            "event_id": row["event_id"], "asset": row["asset"], "service": row["service"],
            "source_event_severity": severity, "source_decision": row["decision"],
            "review_priority": PRIORITY[severity], "priority_basis": rationale,
            "recommended_remediation_work": "Obtain change approval and exact configuration item; capture before/after values; compare effective state with approved baseline; remediate only a verified deviation through approved change control.",
            "required_pre_remediation_evidence": "Change record; actor and timestamp from authorized source; before/after configuration; approved baseline reference.",
            "implementation_status": "Planned only — no configuration change performed",
            "finding_status": "Verification required — no vulnerability confirmed from supplied metadata",
        })
        retest.append({
            "event_id": row["event_id"], "asset": row["asset"], "review_priority": PRIORITY[severity],
            "retest_procedure": "After an approved correction, capture the effective setting, compare it with the approved baseline, and run the affected service check.",
            "required_retest_evidence": "Dated post-change configuration; baseline diff; approved change reference; service test log; reviewer and retest date.",
            "expected_pass_condition": "Effective setting matches approved baseline, no unapproved deviation remains, change is traceable, and relevant service check succeeds.",
            "actual_retest_result": "Not performed — no configuration values or completed change evidence supplied",
            "retest_status": "Not tested — future evidence required",
        })

    assets = sorted({row["asset"] for row in rows})
    asset_summary = []
    for asset in assets:
        asset_events = [row for row in config_rows if row["asset"] == asset]
        counts = Counter(row["severity"] for row in asset_events)
        asset_summary.append({
            "asset": asset, "configuration_change_events": len(asset_events),
            "high_source_severity_events": counts["high"],
            "medium_source_severity_events": counts["medium"],
            "low_source_severity_events": counts["low"],
            "recommended_work_package": "Collect approvals and configuration diffs; compare effective settings with approved baseline; remediate only verified deviations through change control.",
            "current_status": "Evidence collection required — no confirmed vulnerability or completed remediation",
        })

    # Validation: normal, empty, and documented constraint violation.
    empty_ok, empty_message = validate_rows([])
    invalid = [dict(rows[0])]
    invalid[0]["severity"] = "urgent"
    invalid_ok, invalid_message = validate_rows(invalid)
    validation = [
        {"test_id": "T01", "test_case": "Normal input", "expected": "Accept 24 records, 3 assets and 11 configuration-change observations.", "observed": normal_message, "pass_fail": "PASS" if len(rows) == 24 and len(assets) == 3 and len(config_rows) == 11 else "FAIL", "evidence": "evidence/validation_log.txt — T01"},
        {"test_id": "T02", "test_case": "Missing or empty input", "expected": "Reject an empty input.", "observed": empty_message, "pass_fail": "PASS" if not empty_ok else "FAIL", "evidence": "evidence/validation_log.txt — T02"},
        {"test_id": "T03", "test_case": "Constraint violation", "expected": "Reject a synthetic record with unsupported severity 'urgent'.", "observed": invalid_message, "pass_fail": "PASS" if not invalid_ok else "FAIL", "evidence": "evidence/validation_log.txt — T03"},
    ]
    write_csv(ROOT / "remediation_plan.csv", remediation)
    write_csv(ROOT / "retest_evidence_plan.csv", retest)
    write_csv(ROOT / "asset_remediation_summary.csv", asset_summary)
    write_csv(ROOT / "validation_results.csv", validation)
    write_csv(ROOT / "completed_validation_template.csv", validation)

    evidence_dir = ROOT / "evidence"
    evidence_dir.mkdir(exist_ok=True)
    log_lines = [
        "Task 04 — Remediation Plan Validation Log",
        "Dataset: input_practice-data.csv (fictional practice data)",
        "", "T01 — Normal input", f"Expected: {validation[0]['expected']}",
        f"Observed: {normal_message}", f"Result: {validation[0]['pass_fail']}",
        "", "T02 — Empty input", f"Expected: {validation[1]['expected']}",
        f"Observed: {empty_message}", f"Result: {validation[1]['pass_fail']}",
        "", "T03 — Constraint violation", f"Expected: {validation[2]['expected']}",
        f"Observed: {invalid_message}", f"Result: {validation[2]['pass_fail']}",
        "", "Note: Tests validate input handling and reproducibility only. They do not prove that a configuration was insecure or remediated."
    ]
    (evidence_dir / "validation_log.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print(normal_message)
    print(f"Configuration-change observations prioritized: {len(config_rows)}")
    print(f"Assets with remediation work packages: {len(asset_summary)}")
    print("Validation: " + ", ".join(f"{item['test_id']}={item['pass_fail']}" for item in validation))
    print("Generated: remediation_plan.csv, retest_evidence_plan.csv, asset_remediation_summary.csv, validation_results.csv")


if __name__ == "__main__":
    main()
