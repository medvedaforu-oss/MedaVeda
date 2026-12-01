"""Compare against task-start hashes; never read or print credential values."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
baseline = json.loads((HERE / "baseline.json").read_text())
inventory = json.loads((HERE / "razorpay-inventory.json").read_text())


def digest(relative):
    path = ROOT / relative
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


changes = [name for name, expected in baseline["source_hashes"].items()
           if digest(name) != expected]
protected_changes = [name for name, expected in inventory["protected_files"].items()
                     if digest(name) != expected]
mobile = json.loads((ROOT / "docs/audit/billing-remediation-20261126/mobile-source-manifest.json").read_text())
mobile_changes = [name for name, expected in mobile["files"].items()
                  if digest(name) != expected]
result = {
    "baseline_head": baseline["head"],
    "baseline_was_dirty": bool(baseline["status"]),
    "changed_existing_files": changes,
    "protected_files_checked": len(inventory["protected_files"]),
    "protected_files_changed": protected_changes,
    "protected_migrations_checked": len(inventory["protected_migration_files"]),
    "mobile_artifact_source_files_checked": len(mobile["files"]),
    "mobile_artifact_source_differences": mobile_changes,
}
(HERE / "preservation-result.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
raise SystemExit(1 if protected_changes or mobile_changes else 0)
