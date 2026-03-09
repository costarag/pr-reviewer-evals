"""Eval 1: Issue Detection using semantic similarity (embeddings)."""

import json
from typing import List

from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load model once at module level
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


class IssueDetectionMetric(BaseMetric):
    """Measures what fraction of ground truth issues are semantically detected in the review."""

    def __init__(self, threshold: float = 0.75):
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""
        self.success = False

    @property
    def __name__(self):
        return "Issue Detection (Semantic)"

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        review_text = test_case.actual_output
        issues = json.loads(test_case.expected_output)

        if not issues:
            self.score = 1.0
            self.reason = "No issues to detect (clean PR)."
            self.success = True
            return self.score

        model = _get_model()
        review_embedding = model.encode([review_text])

        detected = 0
        details: List[str] = []

        for issue in issues:
            issue_embedding = model.encode([issue["description"]])
            sim = cosine_similarity(review_embedding, issue_embedding)[0][0]
            was_detected = sim >= self.threshold
            if was_detected:
                detected += 1
            details.append(
                f"- '{issue['description'][:60]}...' sim={sim:.3f} {'DETECTED' if was_detected else 'MISSED'}"
            )

        self.score = detected / len(issues)
        self.success = self.score >= self.threshold
        self.reason = f"Detected {detected}/{len(issues)} issues:\n" + "\n".join(details)
        return self.score

    def is_successful(self) -> bool:
        return self.success
