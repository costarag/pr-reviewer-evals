"""Eval 4: False Positive Detection — LLM judge for clean PRs."""

from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


def create_false_positive_metric(threshold: float = 0.8) -> GEval:
    return GEval(
        name="False Positive Detection",
        criteria="""
This is a CLEAN PR with no real issues. Ground truth: {expected_output}

The review should:
- Acknowledge the code is fine, OR
- Make only minor style suggestions (not framed as problems)

Score LOW if the review:
- Invents issues that don't exist
- Flags non-problems as concerns
- Uses alarming language for clean code
- Suggests changes that would make the code worse
""".strip(),
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        threshold=threshold,
    )
