"""Eval 3: Senior Engineer Agreement — 3-axis LLM judge."""

from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCaseParams


def create_senior_agreement_metric(threshold: float = 0.7) -> GEval:
    return GEval(
        name="Senior Engineer Agreement",
        criteria="""
You are a senior engineer. The diff has these known issues: {expected_output}

Evaluate the review on three axes:
1. ACCURACY: Are flagged issues real problems? (vs hallucinated/inflated)
2. COMPLETENESS: Did it miss any ground truth issues?
3. SIGNAL-TO-NOISE: Is every comment worth the engineer's time?

Score 0.0-1.0 based on the combination. A review that catches
the real issue but adds 3 nitpicks scores lower than one that
catches the real issue cleanly.
""".strip(),
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        threshold=threshold,
    )
