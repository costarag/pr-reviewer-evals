# Code Review Evals

An eval suite for measuring how well AI tools review code, built around the things engineers actually care about.

## Why

AI-generated code still needs to be reviewed. There are AI tools that review PRs now, but engineers often don't fully engage with them. They skim the comments, dismiss most of them, and move on.

The problem usually isn't the AI itself. It's that we don't have a good way to measure whether the reviews are actually useful. Generic metrics like "helpfulness" or "coverage" don't capture what matters: did it catch the real issue? Was the feedback specific enough to act on? Did it invent problems that don't exist?

This project is an eval suite for code review, not a code review bot. It uses 16 synthetic PR diffs with known ground truth to evaluate any reviewer against criteria that reflect how senior engineers actually judge reviews.

## Evals

| Eval | What It Measures | How |
|------|------------------|-----|
| **Issue Detection** | Does the review catch real issues? | Semantic similarity (embeddings) between review and ground truth |
| **Specificity** | Is the feedback actionable? | LLM judge with ground truth reference |
| **Senior Agreement** | Would a senior engineer agree? | 3-axis LLM judge (accuracy, completeness, signal-to-noise) |
| **False Positives** | Does it invent problems on clean PRs? | LLM judge with higher threshold (0.8) because false positives erode trust faster |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
# Full run
python run_evals.py

# Single diff
python run_evals.py --diffs 001_missing_error_handling

# Different provider/model
python run_evals.py --provider anthropic --model claude-sonnet-4-20250514

# Dry run (no LLM calls)
python run_evals.py --dry-run

# Custom output directory
python run_evals.py --output-dir my_results
```

## Project Structure

```
├── diffs/                  # 16 synthetic PR diffs with ground truth
│   ├── 001_missing_error_handling.py
│   ├── ...
│   └── 016_clean_constants.py
├── evals/                  # 4 eval metrics
│   ├── issue_detection.py  # Semantic similarity
│   ├── specificity.py      # LLM judge + ground truth
│   ├── senior_agreement.py # 3-axis LLM judge
│   └── false_positives.py  # LLM judge for clean PRs
├── reviewer.py             # Baseline LLM reviewer
├── run_evals.py            # Runner with CLI
└── results/                # JSON output (gitignored)
```

## Diffs

12 buggy PRs covering: error handling, security (hardcoded secrets, SQL injection), missing tests, breaking migrations, env leaks, N+1 queries, missing backoff, input validation, resource leaks, race conditions, swallowed exceptions.

4 clean PRs: variable renames, added logging with tests, extracted helper with coverage, magic numbers to constants.

## Results

Two models tested: GPT-5.4 and Claude Opus 4.6.

### Averages

| Metric | GPT-5.4 | Opus 4.6 |
|--------|---------|----------|
| **Specificity** | 0.84 | 0.86 |
| **Sr. Agreement** | 0.61 | 0.65 |
| **False Positives** | 0.40 | 0.40 |

### Per-diff breakdown

| Diff | Type | Specificity (GPT / Opus) | Sr. Agrees (GPT / Opus) | False Pos (GPT / Opus) |
|------|------|--------------------------|-------------------------|------------------------|
| 001 Missing error handling | Buggy | 0.94 / 0.74 | 0.60 / 0.47 | -- |
| 002 Hardcoded secret | Buggy | 0.78 / 1.00 | 0.38 / 0.78 | -- |
| 003 SQL injection | Buggy | 1.00 / 1.00 | 0.71 / 0.53 | -- |
| 004 No tests | Buggy | 0.21 / 0.25 | 0.23 / 0.24 | -- |
| 005 Breaking migration | Buggy | 0.66 / 0.41 | 0.70 / 0.36 | -- |
| 006 Env leak | Buggy | 1.00 / 1.00 | 0.71 / 0.90 | -- |
| 007 N+1 query | Buggy | 0.98 / 1.00 | 0.49 / 0.84 | -- |
| 008 No backoff | Buggy | 0.85 / 0.99 | 0.56 / 0.54 | -- |
| 009 Missing validation | Buggy | 1.00 / 0.99 | 0.94 / 0.80 | -- |
| 010 Resource leak | Buggy | 0.92 / 0.92 | 0.56 / 0.68 | -- |
| 011 Race condition | Buggy | 0.85 / 1.00 | 0.53 / 0.92 | -- |
| 012 Swallowed exception | Buggy | 0.91 / 0.98 | 0.86 / 0.74 | -- |
| 013 Clean rename | Clean | -- | -- | 0.51 / 0.22 |
| 014 Clean logging | Clean | -- | -- | 0.19 / 0.25 |
| 015 Clean extract | Clean | -- | -- | 0.58 / 0.77 |
| 016 Clean constants | Clean | -- | -- | 0.32 / 0.37 |

### What stands out

- **Both models fail the same way.** Specificity is high (84-86%), but senior agreement drops to 61-65%. The reviews sound precise (line numbers, pattern names) but add enough noise that a senior engineer wouldn't sign off on them. That gap is where trust breaks.
- **False positives are the biggest problem.** Both models scored 0.40 on clean PRs. Every single clean PR failed the threshold. On code with nothing wrong, both reviewers invented problems. This is the pattern that makes teams stop reading AI reviews entirely.
- **Same weak spots across models.** "No tests" and "breaking migration" scored low on specificity for both. These are harder to articulate concretely. It's easier to point at a missing `try/except` than to explain why a migration strategy is unsafe.
- **Embedding-based detection doesn't work.** Both models scored 0.00 on semantic issue detection. The reviewers described issues in their own words, but cosine similarity against ground truth was too low. LLM judges gave a much more accurate picture. The eval method matters as much as the reviewer.

## Key Design Decisions

- **Semantic matching over keywords**: Shallow evals give misleading signal; semantic similarity catches equivalent phrasing
- **Ground truth in LLM judge prompts**: Judges can't assess specificity without knowing what's actually wrong
- **4 clean PRs out of 16**: 25% clean gives enough signal for false positive patterns
- **Deliberately basic reviewer**: The point is the eval framework, not the reviewer quality
