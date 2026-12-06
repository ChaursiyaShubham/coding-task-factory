import shutil
import subprocess
import tempfile
from pathlib import Path
from schema import GeneratedTaskDraft, ValidationMetrics

class TaskValidator:
    def __init__(self, source_repo: str):
        self.source_repo = Path(source_repo).resolve()

    def _run_cmd(self, cmd: list, cwd: Path) -> tuple[int, str]:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return proc.returncode, output

    def validate_and_extract_patches(self, draft: GeneratedTaskDraft) -> tuple[str, str, ValidationMetrics]:
        with tempfile.TemporaryDirectory() as tmp_dir:
            work_repo = Path(tmp_dir) / "repo"
            shutil.copytree(self.source_repo, work_repo)

            logs = {}

            #(Baseline Regression Check)
            code_base, out_base = self._run_cmd(["python", "-m", "pytest"], work_repo)
            
            base_ok = code_base in (0, 5)
            logs["1_baseline_pytest"] = out_base

            
            test_file_path = work_repo / draft.new_test_file
            test_file_path.parent.mkdir(parents=True, exist_ok=True)
            test_file_path.write_text(draft.new_test_code, encoding="utf-8")

            # Test Patch 
            self._run_cmd(["git", "add", draft.new_test_file], work_repo)
            _, test_patch = self._run_cmd(["git", "diff", "--cached"], work_repo)

            code_before, out_before = self._run_cmd(["python", "-m", "pytest", draft.new_test_file], work_repo)
            failed_before = (code_before != 0)
            logs["2_feature_test_before_solution"] = out_before

            
            target_file_path = work_repo / draft.target_file
            target_file_path.write_text(draft.updated_target_code, encoding="utf-8")

            # Reference Patch 
            _, reference_patch = self._run_cmd(["git", "diff", draft.target_file], work_repo)

            code_after_feat, out_after_feat = self._run_cmd(["python", "-m", "pytest", draft.new_test_file], work_repo)
            passed_after = (code_after_feat == 0)
            logs["3_feature_test_after_solution"] = out_after_feat

            code_all_after, out_all_after = self._run_cmd(["python", "-m", "pytest"], work_repo)
            regression_ok = (code_all_after == 0)
            logs["4_full_regression_after_solution"] = out_all_after

            is_valid = all([base_ok, failed_before, passed_after, regression_ok])

            metrics = ValidationMetrics(
                base_regression_passed=base_ok,
                feature_test_failed_before_patch=failed_before,
                feature_test_passed_after_patch=passed_after,
                regression_passed_after_patch=regression_ok,
                is_valid_task=is_valid,
                execution_logs=logs
            )

            return reference_patch, test_patch, metrics
