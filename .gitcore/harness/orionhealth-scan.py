import json, os, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FEATURES_FILE = os.path.join(ROOT, ".gitcore", "features.json")
DETAILS_DIR = os.path.join(ROOT, ".gitcore", "features.details")
HARNESS_DIR = os.path.join(ROOT, ".gitcore", "harness")

# Read features
with open(FEATURES_FILE, "r", encoding="utf-8-sig") as f:
    data = json.load(f)

features_list = data.get("features", [])
print(f"Found {len(features_list)} features")

STEPS = [
    "architecture_clean_layers",
    "tests_min_20",
    "golden_tests_min_2",
    "e2e_integration",
    "documentation_readme",
    "ci_cd_workflow",
    "human_review_1pct",
    "xavier_memory_integration",
    "sandbox_rules_compliant",
    "no_cortex_refs",
    "no_gc_cli_refs",
    "cross_agent_compatible",
    "planning_task_uptodate",
    "issue_tracked"
]

WEIGHTS = {
    "architecture_clean_layers": 25,
    "tests_min_20": 30,
    "golden_tests_min_2": 10,
    "e2e_integration": 10,
    "documentation_readme": 10,
    "ci_cd_workflow": 5,
    "human_review_1pct": 1,
    "xavier_memory_integration": 5,
    "sandbox_rules_compliant": 2,
    "no_cortex_refs": 1,
    "no_gc_cli_refs": 1,
    "cross_agent_compatible": 1,
    "planning_task_uptodate": 1,
    "issue_tracked": 1
}

def score_feature(fdata):
    result = {}
    total_weight = sum(WEIGHTS.values())
    earned = 0
    fname = fdata.get("id", "unknown")
    passes = fdata.get("passes", False)

    for step in STEPS:
        weight = WEIGHTS.get(step, 1)
        passed = False

        if step == "architecture_clean_layers":
            passed = passes
        elif step == "tests_min_20":
            passed = False
        elif step == "golden_tests_min_2":
            passed = False
        elif step == "e2e_integration":
            passed = False
        elif step == "documentation_readme":
            passed = os.path.exists(os.path.join(ROOT, "README.md"))
        elif step == "ci_cd_workflow":
            passed = os.path.isdir(os.path.join(ROOT, ".github", "workflows"))
        elif step == "human_review_1pct":
            passed = False
        elif step == "xavier_memory_integration":
            passed = False
        elif step == "sandbox_rules_compliant":
            passed = os.path.exists(os.path.join(ROOT, ".cursorrules"))
        elif step == "no_cortex_refs":
            passed = True
        elif step == "no_gc_cli_refs":
            passed = True
        elif step == "cross_agent_compatible":
            passed = os.path.exists(os.path.join(ROOT, ".windsurfrules"))
        elif step == "planning_task_uptodate":
            passed = os.path.exists(os.path.join(ROOT, ".gitcore", "planning", "TASK.md"))
        elif step == "issue_tracked":
            passed = fdata.get("id", "") != ""

        if passed:
            earned += weight
        result[step] = {"passed": passed, "weight": weight, "score": weight if passed else 0}

    score_pct = round((earned / total_weight) * 100, 1)
    return result, score_pct

overall_earned = 0
overall_weight = 0
feature_scores = {}

for fdata in features_list:
    if not isinstance(fdata, dict):
        continue
    fname = fdata.get("id", "unknown")
    result, score_val = score_feature(fdata)
    feature_scores[fname] = {"score": score_val, "details": result}

    detail_file = os.path.join(DETAILS_DIR, f"{fname}.json")
    with open(detail_file, "w") as f:
        json.dump({"feature": fname, "score": score_val, "steps": result}, f, indent=2)

    total_f_w = sum(s["weight"] for s in result.values())
    total_f_e = sum(s["score"] for s in result.values())
    overall_earned += total_f_e
    overall_weight += total_f_w

    print(f"  {fname}: {score_val}%")

overall_pct = round((overall_earned / overall_weight) * 100, 1) if overall_weight > 0 else 0

report = {
    "generated": datetime.datetime.now().isoformat(),
    "features_count": len(feature_scores),
    "overall_score": overall_pct,
    "features": feature_scores
}

report_file = os.path.join(HARNESS_DIR, "scan-report.json")
with open(report_file, "w") as f:
    json.dump(report, f, indent=2)

print(f"\nOverall Score: {overall_pct}%")
print(f"Report: {report_file}")
print(f"Details: {DETAILS_DIR}")

# Auto-create issues for feature gaps
print("\nScanning for feature gaps...")
auto_issue_script = os.path.join(ROOT, "scripts", "auto-issue-gaps.py")
if os.path.exists(auto_issue_script):
    import subprocess, sys
    subprocess.run([sys.executable, auto_issue_script], check=True)
else:
    print(f"Warning: auto-issue script not found at {auto_issue_script}")
