import argparse
from pathlib import Path
from repo_analyzer import RepoAnalyzer
from task_generator import TaskGenerator
from validator import TaskValidator
from schema import TaskPackage

def save_markdown_report(pkg: TaskPackage, out_dir: Path):
    v = pkg.validation_evidence
    report = f"""# Coding Task Factory - Validation Evidence Report

## 1. Task Metadata
- **Task ID:** `{pkg.task_id}`
- **Title:** {pkg.title}
- **Repository:** `{pkg.repository_url}`
- **Base Commit:** `{pkg.base_commit}`
- **Overall Status:** {"✅ VALIDATED & VERIFIED" if v.is_valid_task else "❌ VALIDATION FAILED"}

## 2. Problem Statement (Feature Requirement)
{pkg.problem_statement}

## 3. Automated Validation Checks

| Check Stage | Expected | Result |
| :--- | :--- | :--- |
| 1. Baseline Repository Tests | PASS | {"✅ PASS" if v.base_regression_passed else "❌ FAIL"} |
| 2. Feature Test (Before Solution) | FAIL (Fail-to-Pass) | {"✅ FAIL (Expected)" if v.feature_test_failed_before_patch else "❌ UNEXPECTED PASS"} |
| 3. Feature Test (After Solution) | PASS | {"✅ PASS" if v.feature_test_passed_after_patch else "❌ FAIL"} |
| 4. Full Regression Suite (After Solution) | PASS | {"✅ PASS" if v.regression_passed_after_patch else "❌ FAIL"} |

## 4. Reference Patch (`git diff`)
```diff
{pkg.reference_patch}
```

## 5. Test Patch (`git diff`)
```diff
{pkg.test_patch}
```
"""
    (out_dir / "validation_report.md").write_text(report, encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description="Coding Task Factory Pipeline")
    parser.add_argument("--repo", required=True, help="Path to the local Git repository")
    parser.add_argument("--out", default="output", help="Path to the output directory")
    args = parser.parse_args()

    print("[1/4] Analyzing repository structure and metadata...")
    analyzer = RepoAnalyzer(args.repo)
    base_commit = analyzer.get_base_commit()
    repo_url = analyzer.get_repo_url()
    tree, files = analyzer.collect_code_context()

    print("[2/4] Generating feature task, reference solution, and unit tests...")
    generator = TaskGenerator()
    draft = generator.generate_task(tree, files)

    print("[3/4] Running 3-stage validation in an isolated workspace...")
    validator = TaskValidator(args.repo)
    ref_patch, test_patch, metrics = validator.validate_and_extract_patches(draft)

    package = TaskPackage(
        task_id=draft.task_id,
        repository_url=repo_url,
        base_commit=base_commit,
        title=draft.title,
        problem_statement=draft.problem_statement,
        reference_patch=ref_patch,
        test_patch=test_patch,
        validation_evidence=metrics
    )

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "task_package.json").write_text(package.model_dump_json(indent=2), encoding="utf-8")
    save_markdown_report(package, out_dir)

    print(f"[4/4] Pipeline complete! Output saved to: {out_dir.resolve()}")
    print(f"      Task Validation Status (Valid): {metrics.is_valid_task}")

if __name__ == "__main__":
    main()

