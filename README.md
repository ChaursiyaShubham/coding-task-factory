# Coding Task Factory — Automated AI Feature Task & Validation Pipeline

**Team:** DataPulse_26  
**Challenge Track:** Coding Task Factory (Innodata AI Hackathon)

## Overview
Coding Task Factory is an end-to-end automated pipeline that converts any real-world software repository into realistic, solvable, and verifiable feature-development tasks for evaluating AI coding systems.

## Key Architecture & Modules
1. **`repo_analyzer.py`**: Scans repository structure, collects codebase context, and pins the exact starting `base_commit`.
2. **`task_generator.py`**: Uses Gemini LLM with structured schemas (`schema.py`) to synthesize clear feature requirements, reference implementations, and `pytest` verification suites.
3. **`validator.py`**: Executes a 3-stage isolated validation check (Baseline Check, Fail-to-Pass Verification, and Regression Protection).
4. **`main.py`**: Orchestrates the pipeline and exports standardized `task_package.json` and `validation_report.md` artifacts.

## Sample Validation Output
The `output/` directory includes a complete, verified task package (`task_package.json`) and validation report (`validation_report.md`) generated and verified (`is_valid_task: true`) via automated 3-stage testing.

## How to Run
```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key"
python main.py --repo ./sample_repo --out ./output
```

