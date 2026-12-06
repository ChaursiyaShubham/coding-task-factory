import os
import subprocess
from pathlib import Path
from typing import Dict, Tuple

class RepoAnalyzer:
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()
        if not (self.repo_path / ".git").exists():
            raise ValueError(f"दिया गया पाथ एक वैध Git रिपॉजिटरी नहीं है: {self.repo_path}")

    def get_base_commit(self) -> str:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()

    def get_repo_url(self) -> str:
        result = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )
        return result.stdout.strip() or f"local://{self.repo_path.name}"

    def collect_code_context(self, max_files: int = 8) -> Tuple[str, Dict[str, str]]:
        
        files_content: Dict[str, str] = {}
        tree_lines = []

        for root, dirs, files in os.walk(self.repo_path):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "venv", ".venv", "env")]
            rel_root = Path(root).relative_to(self.repo_path)

            for file in sorted(files):
                if file.endswith(".py"):
                    rel_path = str(rel_root / file) if str(rel_root) != "." else file
                    tree_lines.append(f"- {rel_path}")

                    if len(files_content) < max_files and not file.startswith("test_"):
                        full_path = Path(root) / file
                        try:
                            content = full_path.read_text(encoding="utf-8")
                            if len(content) < 12000:
                                files_content[rel_path] = content
                        except Exception:
                            continue

        return "\n".join(tree_lines), files_content
