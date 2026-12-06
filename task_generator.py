import os
import json
from google import genai
from google.genai import types
from schema import GeneratedTaskDraft

class TaskGenerator:
    def __init__(self, api_key: str = None):
        key = api_key or os.environ.get("GEMINI_API_KEY")
        if not key:
            raise EnvironmentError("Please set the GEMINI_API_KEY environment variable.")
        self.client = genai.Client(api_key=key)

    def generate_task(self, repo_tree: str, files_content: dict) -> GeneratedTaskDraft:
        context_blocks = []
        for path, code in files_content.items():
            context_blocks.append(f"### FILE: {path}\n```python\n{code}\n```")
        joined_context = "\n\n".join(context_blocks)

        prompt = f"""
You are a Senior Software Architect and AI Benchmark Engineer.
Based on the Python codebase provided below, design a realistic, solvable, and testable new feature development task.

Strict Rules:
1. Choose a new feature that aligns with the purpose of this repository but does not currently exist in the codebase.
2. The 'problem_statement' must be clear and unambiguous (specify exact function/method names, input parameters, return values, and edge cases), without giving away the solution code.
3. In 'updated_target_code', provide the complete updated source code for the chosen 'target_file', preserving all existing functionality (no regressions) while cleanly implementing the new feature.
4. In 'new_test_code', write comprehensive unit tests using 'pytest' that verify the new feature. These tests MUST fail on the original codebase and pass once the updated code is applied.

Repository File Structure:
{repo_tree}

Existing Codebase:
{joined_context}
"""

        response = self.client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GeneratedTaskDraft,
                temperature=0.3
            )
        )

        data = json.loads(response.text)
        return GeneratedTaskDraft(**data)
