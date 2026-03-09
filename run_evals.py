"""Run the code review eval suite."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from deepeval.test_case import LLMTestCase

from diffs import load_all_diffs
from evals import (
    IssueDetectionMetric,
    create_false_positive_metric,
    create_senior_agreement_metric,
    create_specificity_metric,
)
from reviewer import review_diff


def build_test_case(diff_entry: dict, review: str) -> LLMTestCase:
    return LLMTestCase(
        input=diff_entry["diff"],
        actual_output=review,
        expected_output=json.dumps(diff_entry["ground_truth"]["issues"]),
    )


def run_buggy_evals(test_case: LLMTestCase) -> dict:
    """Run issue_detection, specificity, and senior_agreement metrics."""
    results = {}
    metrics = [
        ("issue_detection", IssueDetectionMetric()),
        ("specificity", create_specificity_metric()),
        ("senior_agreement", create_senior_agreement_metric()),
    ]
    for name, metric in metrics:
        try:
            metric.measure(test_case)
            results[name] = {
                "score": metric.score,
                "success": metric.is_successful(),
                "reason": metric.reason,
            }
        except Exception as e:
            print(f"    [ERROR] {name}: {e}")
            results[name] = {"score": None, "success": False, "reason": str(e)}
    return results


def run_clean_evals(test_case: LLMTestCase) -> dict:
    """Run false_positives metric only."""
    results = {}
    metric = create_false_positive_metric()
    try:
        metric.measure(test_case)
        results["false_positives"] = {
            "score": metric.score,
            "success": metric.is_successful(),
            "reason": metric.reason,
        }
    except Exception as e:
        print(f"    [ERROR] false_positives: {e}")
        results["false_positives"] = {"score": None, "success": False, "reason": str(e)}
    return results


def format_score(score, success):
    if score is None:
        return "ERR"
    mark = "pass" if success else "FAIL"
    return f"{score:.2f} ({mark})"


def print_summary(all_results: list) -> None:
    """Print a summary table to stdout."""
    header = f"{'Diff':<35} {'Type':<15} {'Detection':<14} {'Specificity':<14} {'Sr. Agrees':<14} {'False Pos':<14}"
    sep = "-" * len(header)
    print(f"\n{sep}")
    print(header)
    print(sep)

    for r in all_results:
        name = r["name"]
        is_clean = r["is_clean"]
        evals = r["evals"]

        if is_clean:
            dtype = "Clean PR"
            det = spec = senior = "--"
            fp = format_score(
                evals.get("false_positives", {}).get("score"),
                evals.get("false_positives", {}).get("success", False),
            )
        else:
            dtype = "Buggy"
            det = format_score(
                evals.get("issue_detection", {}).get("score"),
                evals.get("issue_detection", {}).get("success", False),
            )
            spec = format_score(
                evals.get("specificity", {}).get("score"),
                evals.get("specificity", {}).get("success", False),
            )
            senior = format_score(
                evals.get("senior_agreement", {}).get("score"),
                evals.get("senior_agreement", {}).get("success", False),
            )
            fp = "--"

        print(f"{name:<35} {dtype:<15} {det:<14} {spec:<14} {senior:<14} {fp:<14}")

    print(sep)

    # Summary stats
    buggy = [r for r in all_results if not r["is_clean"]]
    clean = [r for r in all_results if r["is_clean"]]

    if buggy:
        det_scores = [r["evals"]["issue_detection"]["score"] for r in buggy if r["evals"].get("issue_detection", {}).get("score") is not None]
        spec_scores = [r["evals"]["specificity"]["score"] for r in buggy if r["evals"].get("specificity", {}).get("score") is not None]
        senior_scores = [r["evals"]["senior_agreement"]["score"] for r in buggy if r["evals"].get("senior_agreement", {}).get("score") is not None]

        if det_scores:
            print(f"Avg Detection:  {sum(det_scores)/len(det_scores):.2f}")
        if spec_scores:
            print(f"Avg Specificity: {sum(spec_scores)/len(spec_scores):.2f}")
        if senior_scores:
            print(f"Avg Sr. Agreement: {sum(senior_scores)/len(senior_scores):.2f}")

    if clean:
        fp_scores = [r["evals"]["false_positives"]["score"] for r in clean if r["evals"].get("false_positives", {}).get("score") is not None]
        if fp_scores:
            print(f"Avg False Pos:  {sum(fp_scores)/len(fp_scores):.2f}")

    print()


def main():
    parser = argparse.ArgumentParser(description="Run code review evals")
    parser.add_argument("--provider", type=str, help="LLM provider (openai or anthropic)")
    parser.add_argument("--model", type=str, help="Model name")
    parser.add_argument("--diffs", type=str, nargs="*", help="Subset of diff names to run (e.g. 001_missing_error_handling)")
    parser.add_argument("--output-dir", type=str, default="results", help="Output directory for results JSON")
    parser.add_argument("--dry-run", action="store_true", help="Load diffs and show plan without calling LLM")
    args = parser.parse_args()

    diffs = load_all_diffs()
    print(f"Loaded {len(diffs)} diffs.")

    if args.diffs:
        diffs = [d for d in diffs if d["name"] in args.diffs]
        print(f"Filtered to {len(diffs)} diffs: {[d['name'] for d in diffs]}")

    if not diffs:
        print("No diffs to evaluate.")
        sys.exit(0)

    if args.dry_run:
        for d in diffs:
            kind = "clean" if d["ground_truth"]["is_clean"] else "buggy"
            n_issues = len(d["ground_truth"]["issues"])
            print(f"  {d['name']} ({kind}, {n_issues} issues)")
        print("\nDry run complete. No LLM calls made.")
        return

    all_results = []

    for i, diff_entry in enumerate(diffs, 1):
        name = diff_entry["name"]
        is_clean = diff_entry["ground_truth"]["is_clean"]
        kind = "clean" if is_clean else "buggy"
        print(f"\n[{i}/{len(diffs)}] {name} ({kind})")

        # Get review
        print("  Reviewing...")
        try:
            review = review_diff(diff_entry["diff"], provider=args.provider, model=args.model)
        except Exception as e:
            print(f"  [ERROR] Review failed: {e}")
            all_results.append({
                "name": name,
                "is_clean": is_clean,
                "review": None,
                "evals": {},
                "error": str(e),
            })
            continue

        print(f"  Review length: {len(review)} chars")

        # Build test case
        test_case = build_test_case(diff_entry, review)

        # Run evals
        print("  Evaluating...")
        if is_clean:
            evals = run_clean_evals(test_case)
        else:
            evals = run_buggy_evals(test_case)

        all_results.append({
            "name": name,
            "is_clean": is_clean,
            "review": review,
            "evals": evals,
        })

    # Print summary
    print_summary(all_results)

    # Save results
    os.makedirs(args.output_dir, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(args.output_dir, f"eval_results_{timestamp}.json")
    with open(output_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()
