#!/usr/bin/env python3
"""
swal-features-migrate.py - Canonical features.json v2 migration script.

Migrates legacy feature tracking JSON files across SWAL repositories to features.json v2.
Idempotent, additive, and backward-compatible.
"""

import sys
import os
import json
import argparse
from datetime import datetime
from pathlib import Path

# Possible relative feature file locations within a repo
FEATURE_FILE_LOCATIONS = [
    os.path.join(".gitcore", "features.json"),
    "features.json",
    os.path.join("docs", "features.json"),
    os.path.join(".xavier", "feature-maturity.json")
]


def load_json_file(filepath):
    """
    Safely load a JSON file, handling UTF-8 BOM if present.
    Returns (data, None) if successful, or (None, error_str) if corrupt.
    """
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read().strip()
            if not content:
                return None, "File is empty"
            data = json.loads(content)
            return data, None
    except json.JSONDecodeError as err:
        return None, f"JSON decode error: {err}"
    except Exception as err:
        return None, f"Read error: {err}"


def find_feature_files(repo_path):
    """
    Find feature JSON files given a repository path or root workspace directory.
    """
    repo_path = Path(repo_path).resolve()
    found_files = []

    if repo_path.is_file():
        return [repo_path]

    if not repo_path.exists():
        return []

    # Check directly in repo_path first
    for rel_loc in FEATURE_FILE_LOCATIONS:
        candidate = repo_path / rel_loc
        if candidate.is_file():
            found_files.append(candidate)

    # If no feature files directly found in repo_path, check one level down (workspace of repos)
    if not found_files:
        for sub in repo_path.iterdir():
            if sub.is_dir() and not sub.name.startswith('.'):
                for rel_loc in FEATURE_FILE_LOCATIONS:
                    candidate = sub / rel_loc
                    if candidate.is_file() and candidate not in found_files:
                        found_files.append(candidate)

    return found_files


def normalize_features_v2(data, repo_name="swal-repo"):
    """
    Normalize raw feature data to features.json v2 structure while preserving existing properties.
    Returns (normalized_data, was_already_v2).
    """
    if not isinstance(data, dict):
        # Format variant where root is list of features
        if isinstance(data, list):
            raw_features = data
            raw_metadata = {}
            raw_root = {}
        else:
            raw_features = []
            raw_metadata = {}
            raw_root = {}
    else:
        raw_root = dict(data)
        raw_metadata = dict(data.get("metadata", {})) if isinstance(data.get("metadata"), dict) else {}
        raw_features = data.get("features", [])

    # Extract features if raw_features is dict (e.g., shelf format: {"SRC-FUN-001": {...}})
    features_list = []
    if isinstance(raw_features, dict):
        for key, val in raw_features.items():
            if isinstance(val, dict):
                item = dict(val)
                if "id" not in item:
                    item["id"] = key
                features_list.append(item)
    elif isinstance(raw_features, list):
        for item in raw_features:
            if isinstance(item, dict):
                features_list.append(dict(item))

    today_str = datetime.now().strftime("%Y-%m-%d")

    normalized_features = []
    passing_count = 0
    failing_count = 0

    for feat in features_list:
        norm_feat = dict(feat)

        feat_id = str(norm_feat.get("id") or norm_feat.get("name") or f"feature_{len(normalized_features)+1}")
        norm_feat["id"] = feat_id

        feat_name = str(norm_feat.get("name") or norm_feat.get("description") or feat_id)
        norm_feat["name"] = feat_name

        # Calculate progress_pct and status tolerantly
        passes = norm_feat.get("passes")
        existing_pct = norm_feat.get("progress_pct")
        existing_status = norm_feat.get("status")

        if existing_pct is not None:
            try:
                progress_pct = float(existing_pct)
            except (ValueError, TypeError):
                progress_pct = 100.0 if passes is True else 0.0
        else:
            if passes is True or existing_status in ["passing", "completed"]:
                progress_pct = 100.0
            elif passes is False:
                progress_pct = 0.0
            elif existing_status == "in_progress":
                progress_pct = 50.0
            else:
                progress_pct = 0.0

        progress_pct = max(0.0, min(100.0, progress_pct))
        norm_feat["progress_pct"] = round(progress_pct, 2)

        if existing_status and isinstance(existing_status, str):
            status = existing_status
        else:
            if passes is True or progress_pct == 100.0:
                status = "passing"
            elif passes is False:
                status = "failing"
            elif progress_pct > 0:
                status = "in_progress"
            else:
                status = "pending"

        norm_feat["status"] = status

        if status == "passing" or passes is True or progress_pct == 100.0:
            passing_count += 1
        else:
            failing_count += 1

        norm_feat.setdefault("priority", norm_feat.get("priority", "P2"))
        norm_feat.setdefault("category", norm_feat.get("category", "general"))
        norm_feat.setdefault("github_issue", norm_feat.get("github_issue", None))
        norm_feat.setdefault("verified_by", norm_feat.get("verified_by", None))
        norm_feat.setdefault("last_tested", norm_feat.get("last_tested", None))

        normalized_features.append(norm_feat)

    total_features = len(normalized_features)
    if total_features > 0:
        overall_progress_pct = round(
            sum(f["progress_pct"] for f in normalized_features) / total_features, 2
        )
    else:
        overall_progress_pct = 0.0

    if overall_progress_pct == 100.0:
        meta_status = "completed"
    elif overall_progress_pct > 0:
        meta_status = "in_progress"
    else:
        meta_status = "pending"

    # Check if already v2 compliant
    was_v2 = (
        isinstance(data, dict)
        and "metadata" in data
        and isinstance(data["metadata"], dict)
        and "overall_progress_pct" in data["metadata"]
        and data["metadata"].get("overall_progress_pct") == overall_progress_pct
        and "features" in data
        and isinstance(data["features"], list)
    )

    metadata = dict(raw_metadata)
    metadata["project"] = metadata.get("project") or raw_root.get("project") or repo_name
    metadata["version"] = metadata.get("version") or metadata.get("protocol_version") or raw_root.get("version") or "2.0.0"
    metadata["created"] = metadata.get("created") or today_str
    metadata["updated"] = today_str
    metadata["total_features"] = total_features
    metadata["passing"] = passing_count
    metadata["failing"] = failing_count
    metadata["overall_progress_pct"] = overall_progress_pct
    metadata["status"] = metadata.get("status") or meta_status

    result = dict(raw_root)
    result["metadata"] = metadata
    result["features"] = normalized_features

    return result, was_v2


def process_repo(filepath, apply_changes=False):
    """
    Process a single feature JSON file.
    """
    filepath = Path(filepath).resolve()
    repo_name = filepath.parent.name
    if repo_name in [".gitcore", "docs", ".xavier"]:
        repo_name = filepath.parent.parent.name

    data, error = load_json_file(filepath)
    if error:
        return {
            "path": str(filepath),
            "status": "CORRUPT",
            "error": error
        }

    normalized, was_v2 = normalize_features_v2(data, repo_name=repo_name)

    if apply_changes and not was_v2:
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(normalized, f, indent=2, ensure_ascii=False)
                f.write("\n")
            return {
                "path": str(filepath),
                "status": "MIGRATED",
                "overall_progress_pct": normalized["metadata"]["overall_progress_pct"],
                "total_features": normalized["metadata"]["total_features"]
            }
        except Exception as err:
            return {
                "path": str(filepath),
                "status": "WRITE_ERROR",
                "error": str(err)
            }

    status_str = "COMPLIANT_V2" if was_v2 else "MIGRABLE"
    return {
        "path": str(filepath),
        "status": status_str,
        "overall_progress_pct": normalized["metadata"]["overall_progress_pct"],
        "total_features": normalized["metadata"]["total_features"]
    }


def main():
    parser = argparse.ArgumentParser(
        description="Migrate SWAL repository features.json files to v2 schema"
    )
    parser.add_argument(
        "--repo",
        type=str,
        default=".",
        help="Path to repository or workspace folder (default: current directory)"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply migration changes to files (default: dry-run)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform dry-run scan without modifying files"
    )

    args = parser.parse_args()
    apply_mode = args.apply and not args.dry_run

    files = find_feature_files(args.repo)
    if not files:
        print(f"[WARN] No features.json files found at path: {args.repo}")
        sys.exit(0)

    mode_label = "APPLY" if apply_mode else "DRY-RUN"
    print(f"=== SWAL features.json v2 Migration ({mode_label}) ===")
    print(f"Found {len(files)} feature file(s):\n")

    migrable_count = 0
    compliant_count = 0
    corrupt_count = 0

    for filepath in files:
        res = process_repo(filepath, apply_changes=apply_mode)
        status = res["status"]
        path = res["path"]

        if status == "CORRUPT":
            corrupt_count += 1
            print(f"❌ [CORRUPT]  {path}")
            print(f"   Reason: {res['error']}")
        elif status == "COMPLIANT_V2":
            compliant_count += 1
            print(f"✅ [COMPLIANT] {path} (overall_progress_pct: {res['overall_progress_pct']}%, features: {res['total_features']})")
        elif status == "MIGRATED":
            migrable_count += 1
            print(f"🚀 [MIGRATED]  {path} (overall_progress_pct: {res['overall_progress_pct']}%)")
        elif status == "MIGRABLE":
            migrable_count += 1
            print(f"⚠️  [MIGRABLE]  {path} (overall_progress_pct: {res['overall_progress_pct']}%, features: {res['total_features']})")

    print("\n=== Summary ===")
    print(f"Total files: {len(files)}")
    print(f"Compliant (v2): {compliant_count}")
    print(f"Migrable: {migrable_count}")
    print(f"Corrupt: {corrupt_count}")


if __name__ == "__main__":
    main()
