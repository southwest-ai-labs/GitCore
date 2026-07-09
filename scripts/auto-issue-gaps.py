import json
import os
import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPORT_FILE = os.path.join(ROOT, ".gitcore", "harness", "scan-report.json")
ISSUES_DIR = os.path.join(ROOT, ".github", "issues")

def main():
    if not os.path.exists(REPORT_FILE):
        print(f"Report file not found: {REPORT_FILE}")
        return

    with open(REPORT_FILE, "r") as f:
        report = json.load(f)

    if not os.path.exists(ISSUES_DIR):
        os.makedirs(ISSUES_DIR)

    features = report.get("features", {})
    created_count = 0
    updated_count = 0

    for fid, fdata in features.items():
        score = fdata.get("score", 0)
        if score < 50:
            filename = f"HARNESS_{fid}.md"
            filepath = os.path.join(ISSUES_DIR, filename)

            title = f"[harness] {fid} score {score}% - gaps detected"
            labels = ["harness", "enhancement"]

            details = fdata.get("details", {})
            failed_steps = [s for s, d in details.items() if not d.get("passed")]

            body = f"The feature `{fid}` scored {score}% in the OrionHealth scan.\n\n"
            body += "### Failed Steps:\n"
            for step in failed_steps:
                weight = details[step].get("weight", 0)
                body += f"- **{step}** (weight: {weight}) - *Step failed validation check*\n"

            body += f"\n*Report generated on: {report.get('generated')}*"

            content = "---\n"
            content += f'title: "{title}"\n'
            content += "labels:\n"
            for label in labels:
                content += f"  - {label}\n"
            content += "---\n\n"
            content += body

            is_update = os.path.exists(filepath)
            with open(filepath, "w") as f:
                f.write(content)

            if is_update:
                updated_count += 1
                print(f"Updated issue: {filename}")
            else:
                created_count += 1
                print(f"Created issue: {filename}")

    print(f"\nDone. Created {created_count} issues, updated {updated_count} issues.")

if __name__ == "__main__":
    main()
