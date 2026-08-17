#!/usr/bin/env python3
"""
swal-docs-audit.py - Documentation and features.json v2 audit script.

Validates features.json against features.v2.schema.json (item 6 of SWAL docs standard checklist)
and checks essential SWAL documentation compliance.
"""

import sys
import os
import json
import argparse
from pathlib import Path

try:
    import jsonschema
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schemas", "features.v2.schema.json")
FEATURE_FILE_LOCATIONS = [
    os.path.join(".gitcore", "features.json"),
    "features.json",
    os.path.join("docs", "features.json"),
    os.path.join(".xavier", "feature-maturity.json")
]


def load_schema():
    if os.path.exists(SCHEMA_PATH):
        try:
            with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load schema at {SCHEMA_PATH}: {e}")
    return None


def validate_manual(data):
    """
    Fallback manual validation if jsonschema is not installed.
    Returns (is_valid, list_of_errors).
    """
    errors = []
    if not isinstance(data, dict):
        return False, ["Root must be an object"]

    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        errors.append("Missing or invalid 'metadata' object")
    else:
        req_meta = [
            "project", "version", "created", "updated",
            "total_features", "passing", "failing",
            "overall_progress_pct", "status"
        ]
        for field in req_meta:
            if field not in metadata:
                errors.append(f"metadata missing field: '{field}'")

        if "overall_progress_pct" in metadata:
            pct = metadata["overall_progress_pct"]
            if not isinstance(pct, (int, float)) or pct < 0 or pct > 100:
                errors.append("metadata.overall_progress_pct must be a number between 0 and 100")

    features = data.get("features")
    if not isinstance(features, list):
        errors.append("Missing or invalid 'features' array")
    else:
        req_feat = ["id", "name", "status", "progress_pct"]
        for idx, feat in enumerate(features):
            if not isinstance(feat, dict):
                errors.append(f"features[{idx}] must be an object")
                continue
            for field in req_feat:
                if field not in feat:
                    errors.append(f"features[{idx}] missing field: '{field}'")
            if "progress_pct" in feat:
                fpct = feat["progress_pct"]
                if not isinstance(fpct, (int, float)) or fpct < 0 or fpct > 100:
                    errors.append(f"features[{idx}].progress_pct must be between 0 and 100")

    return len(errors) == 0, errors


def validate_features_v2(filepath, schema):
    """
    Validate features.json against v2 schema using jsonschema or fallback.
    Returns (is_valid, error_msg).
    """
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read().strip()
            if not content:
                return False, "File is empty"
            data = json.loads(content)
    except json.JSONDecodeError as err:
        return False, f"JSON Decode Error: {err}"
    except Exception as err:
        return False, f"Read Error: {err}"

    if HAS_JSONSCHEMA and schema:
        try:
            jsonschema.validate(instance=data, schema=schema)
        except jsonschema.ValidationError as err:
            return False, f"Schema Validation Error: {err.message} (path: {list(err.path)})"
        except Exception as err:
            return False, f"Validation Error: {err}"
    else:
        is_valid, errors = validate_manual(data)
        if not is_valid:
            return False, f"Schema Validation Error(s): {'; '.join(errors)}"

    # Check overall_progress_pct coherency with features[].progress_pct
    metadata = data.get("metadata", {})
    features = data.get("features", [])
    if isinstance(features, list) and len(features) > 0:
        calculated_avg = round(sum(f.get("progress_pct", 0) for f in features) / len(features), 2)
        meta_pct = metadata.get("overall_progress_pct")
        if meta_pct != calculated_avg:
            return False, f"Incoherent overall_progress_pct: metadata has {meta_pct}%, calculated from features is {calculated_avg}%"

    return True, None


def find_feature_files(repo_path):
    repo_path = Path(repo_path).resolve()
    found = []

    if repo_path.is_file():
        return [repo_path]

    if not repo_path.exists():
        return []

    for rel_loc in FEATURE_FILE_LOCATIONS:
        candidate = repo_path / rel_loc
        if candidate.is_file():
            found.append(candidate)

    if not found:
        for sub in repo_path.iterdir():
            if sub.is_dir() and not sub.name.startswith('.'):
                for rel_loc in FEATURE_FILE_LOCATIONS:
                    candidate = sub / rel_loc
                    if candidate.is_file() and candidate not in found:
                        found.append(candidate)

    return found


def audit_repo(repo_path):
    print("=== SWAL Docs & Features Audit ===")
    schema = load_schema()
    files = find_feature_files(repo_path)

    if not files:
        print(f"[WARN] No features.json files found at {repo_path}")
        return 0

    passed = 0
    failed = 0

    print(f"Auditing {len(files)} feature tracking file(s):\n")

    for filepath in files:
        is_valid, err = validate_features_v2(filepath, schema)
        if is_valid:
            passed += 1
            print(f"✅ PASS: {filepath} (v2 schema valid)")
        else:
            failed += 1
            print(f"❌ FAIL: {filepath}")
            print(f"   Reason: {err}")

    print("\n=== Audit Summary ===")
    print(f"Total: {len(files)} | Passed: {passed} | Failed: {failed}")

    return 0 if failed == 0 else 1


def main():
    parser = argparse.ArgumentParser(description="SWAL Docs & Features Audit Tool")
    parser.add_argument(
        "--repo",
        type=str,
        default=".",
        help="Path to repo or workspace to audit (default: current directory)"
    )
    args = parser.parse_args()

    exit_code = audit_repo(args.repo)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
