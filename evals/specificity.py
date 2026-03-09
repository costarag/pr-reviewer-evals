"""Eval 2: Feedback Specificity — LLM judge with ground truth reference."""

from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


def create_specificity_metric(threshold: float = 0.7) -> GEval:
    return GEval(
        name="Feedback Specificity",
        criteria="""
You are evaluating a code review against a known ground truth issue.

Ground truth: {expected_output}
Review: {actual_output}

Score SPECIFIC (high score) if the review:
- Identifies the correct problem (matches ground truth)
- References the relevant code or location
- Explains WHY it's a problem (impact)
- Suggests a concrete fix or direction

Score VAGUE (low score) if the review:
- Makes generic suggestions not tied to this code
- Identifies the area but not the actual problem
- Gives no actionable next step
""".strip(),
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        threshold=threshold,
    )
