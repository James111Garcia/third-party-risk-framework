"""
Rebuild every dataset and chart in the project, in the right order.

Run from the project root:
    python src/run_all.py
"""

import runpy
from pathlib import Path

SRC = Path(__file__).resolve().parent
STEPS = [
    ("Part 3: supplier inventory", "build_dataset.py"),
    ("Part 4: tiering", "tiering.py"),
    ("Part 5: questionnaire", "build_questionnaire.py"),
    ("Part 5: risk assessment", "assessment.py"),
    ("Part 6: dependencies and scenarios", "dependencies.py"),
    ("Part 7: contract gaps", "contracts.py"),
    ("Part 8: monitoring", "monitoring.py"),
]

if __name__ == "__main__":
    for label, script in STEPS:
        print(f"\n=== {label} ({script}) ===")
        runpy.run_path(str(SRC / script), run_name="__main__")
    print("\nAll steps complete.")
