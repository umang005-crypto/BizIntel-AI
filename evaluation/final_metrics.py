import json
import csv

from pathlib import Path
from statistics import mean, median
from collections import Counter


BASE = Path("evaluation/results")

INPUT_PATH = BASE / "final_benchmark.json"
SUMMARY_PATH = BASE / "final_benchmark_summary.json"
CSV_PATH = BASE / "final_benchmark_details.csv"


def percentage(value, total):

    return round(
        100 * value / total, 2
    ) if total else None


def latency_stats(records, field):

    values = [
        r[field]
        for r in records
        if r.get(field) is not None
    ]

    return {
        "observations": len(values),
        "mean": round(mean(values), 3) if values else None,
        "median": round(median(values), 3) if values else None,
        "minimum": round(min(values), 3) if values else None,
        "maximum": round(max(values), 3) if values else None,
    }


def calculate_metrics(records):

    total = len(records)

    valid = sum(
        r.get("sql_valid") is True for r in records
    )

    executed = sum(
        r.get("executed") is True for r in records
    )

    correct = sum(
        r.get("correct") is True for r in records
    )

    semantic = sum(
        r.get("semantic_correct") is True for r in records
    )

    semantic_reviewed = sum(
        r.get("semantic_correct") is not None
        for r in records
    )

    jointly_correct = sum(
        r.get("correct") is True
        and r.get("semantic_correct") is True
        for r in records
    )

    feedback_used = sum(
        r.get("feedback_used") is True for r in records
    )

    rejected = sum(
        r["status"] == "human_rejected"
        for r in records
    )

    return {
        "total_questions": total,
        "valid_queries": valid,
        "executed_queries": executed,
        "correct_queries": correct,
        "semantic_correct_queries": semantic,
        "semantic_reviewed_queries": semantic_reviewed,
        "jointly_correct_queries": jointly_correct,

        "sql_validity_rate": percentage(valid, total),
        "execution_success_rate": percentage(executed, total),
        "execution_accuracy": percentage(correct, total),
        "semantic_accuracy": percentage(semantic, total),
        "joint_accuracy": percentage(jointly_correct, total),

        "semantic_accuracy_reviewed_only": percentage(
            semantic, semantic_reviewed
        ),

        "feedback_retrieval_coverage": percentage(
            feedback_used, total
        ),

        "human_rejection_rate": percentage(
            rejected, total
        ),

        "generation_latency_seconds": latency_stats(
            records, "generation_latency_seconds"
        ),

        "execution_latency_seconds": latency_stats(
            records, "execution_latency_seconds"
        ),

        "status_distribution": dict(
            Counter(r["status"] for r in records)
        ),
    }


def compare_configurations(baseline, enhanced):

    a = {r["question_id"]: r for r in baseline}
    b = {r["question_id"]: r for r in enhanced}

    assert set(a) == set(b)

    outcomes = {
        "both_correct": [],
        "both_incorrect": [],
        "improved": [],
        "regressed": [],
    }

    for question_id in sorted(a):

        before = a[question_id]["correct"]
        after = b[question_id]["correct"]

        if before and after:
            outcomes["both_correct"].append(question_id)

        elif not before and not after:
            outcomes["both_incorrect"].append(question_id)

        elif not before and after:
            outcomes["improved"].append(question_id)

        else:
            outcomes["regressed"].append(question_id)

    return outcomes


def main():

    data = json.loads(INPUT_PATH.read_text())

    assert data["complete"] is True

    records = data["records"]

    assert len(records) == 100
    assert all(r["terminal"] for r in records)

    assert len({
        (r["question_id"], r["configuration"])
        for r in records
    }) == 100

    baseline = [
        r for r in records
        if r["configuration"] == "baseline"
    ]

    enhanced = [
        r for r in records
        if r["configuration"] == "enhanced"
    ]

    assert len(baseline) == len(enhanced) == 50

    assert not any(
        r.get("feedback_used") for r in baseline
    )

    a = calculate_metrics(baseline)
    b = calculate_metrics(enhanced)

    paired = compare_configurations(
        baseline, enhanced
    )

    improvement = round(
        b["execution_accuracy"]
        - a["execution_accuracy"],
        2
    )

    baseline_errors = (
        a["total_questions"] - a["correct_queries"]
    )

    enhanced_errors = (
        b["total_questions"] - b["correct_queries"]
    )

    error_reduction = (
        round(
            100 * (baseline_errors - enhanced_errors)
            / baseline_errors,
            2
        )
        if baseline_errors else None
    )

    categories = {}

    for category in sorted({
        r["category"] for r in records
    }):

        categories[category] = {
            "baseline": calculate_metrics([
                r for r in baseline
                if r["category"] == category
            ]),
            "enhanced": calculate_metrics([
                r for r in enhanced
                if r["category"] == category
            ]),
        }

    summary = {
        "benchmark": "BizIntel AI Final A/B",
        "total_attempts": len(records),
        "baseline": a,
        "enhanced": b,
        "accuracy_improvement_pp": improvement,
        "relative_error_reduction_pct": error_reduction,
        "paired_outcomes": paired,
        "category_metrics": categories,
    }

    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, allow_nan=False)
    )

    fields = [
        "question_id",
        "category",
        "configuration",
        "question",
        "sql",
        "sql_valid",
        "executed",
        "correct",
        "semantic_correct",
        "feedback_used",
        "feedback_sources",
        "generation_latency_seconds",
        "execution_latency_seconds",
        "status",
    ]

    with CSV_PATH.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore",
        )

        writer.writeheader()

        for record in records:
            writer.writerow(record)

    print("\n" + "=" * 70)
    print("BIZINTEL AI — FINAL BENCHMARK REPORT")
    print("=" * 70)

    print(f"{'Metric':<38}{'Baseline':>14}{'Enhanced':>14}")
    print("-" * 70)

    metrics = [
        ("Execution accuracy", "execution_accuracy"),
        ("SQL validity rate", "sql_validity_rate"),
        ("Execution success rate", "execution_success_rate"),
        ("Semantic accuracy", "semantic_accuracy"),
        ("Joint accuracy", "joint_accuracy"),
        ("Feedback retrieval", "feedback_retrieval_coverage"),
        ("Human rejection rate", "human_rejection_rate"),
    ]

    for label, key in metrics:

        print(
            f"{label:<38}"
            f"{a[key]:>13.2f}%"
            f"{b[key]:>13.2f}%"
        )

    print("-" * 70)

    print(
        "Mean generation latency (seconds):",
        a["generation_latency_seconds"]["mean"],
        "vs",
        b["generation_latency_seconds"]["mean"],
    )

    print(
        "Accuracy improvement:",
        improvement,
        "percentage points",
    )

    print(
        "Relative error reduction:",
        error_reduction,
    )

    print("\nPAIRED QUESTION OUTCOMES")

    for outcome, ids in paired.items():

        print(outcome, len(ids), ids)

    print("\nCATEGORY-WISE EXECUTION ACCURACY")

    for category, result in categories.items():

        print(
            category,
            "| Baseline:",
            result["baseline"]["execution_accuracy"],
            "| Enhanced:",
            result["enhanced"]["execution_accuracy"],
        )

    print("\nQUESTION-LEVEL RESULTS")

    for record in records:

        print(
            record["question_id"],
            record["configuration"],
            "| Correct:", record["correct"],
            "| Semantic:", record["semantic_correct"],
            "| Feedback:", record["feedback_used"],
            "| Status:", record["status"],
        )

    print("\nSaved summary:", SUMMARY_PATH)
    print("Saved details:", CSV_PATH)


if __name__ == "__main__":
    main()
