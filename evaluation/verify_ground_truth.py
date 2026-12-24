import json
import hashlib

from pathlib import Path
from decimal import Decimal
from datetime import datetime, date, timezone

from agent1.tools import execute_sql
from agent1.approval_store import ALLOWED_TABLES
from practice.sql_validator import validate_sql

from evaluation.result_comparator import compare_results


DATASET_PATH = Path(
    "evaluation/datasets/pilot_questions.json"
)

OUTPUT_PATH = Path(
    "evaluation/results/ground_truth_results.json"
)


def encode_value(value):

    if isinstance(value, Decimal):
        return {
            "type": "decimal",
            "value": str(value),
        }

    if isinstance(value, datetime):
        return {
            "type": "datetime",
            "value": value.isoformat(),
        }

    if isinstance(value, date):
        return {
            "type": "date",
            "value": value.isoformat(),
        }

    if value is None or isinstance(
        value, (str, int, float, bool)
    ):
        return value

    raise TypeError(
        f"Unsupported type: {type(value).__name__}"
    )


def decode_value(value):

    if not isinstance(value, dict):
        return value

    value_type = value["type"]
    raw_value = value["value"]

    if value_type == "decimal":
        return Decimal(raw_value)

    if value_type == "datetime":
        return datetime.fromisoformat(raw_value)

    if value_type == "date":
        return date.fromisoformat(raw_value)

    raise ValueError(
        f"Unknown value type: {value_type}"
    )


def verify_ground_truth():

    dataset_bytes = DATASET_PATH.read_bytes()

    questions = json.loads(dataset_bytes)

    dataset_hash = hashlib.sha256(
        dataset_bytes
    ).hexdigest()

    records = []
    independently_checked = 0

    for question in questions:

        question_id = question["id"]
        sql = question["ground_truth_sql"]

        print("\n" + "=" * 60)
        print("QUESTION:", question_id)
        print(question["question"])
        print("=" * 60)

        valid, message = validate_sql(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )

        if not valid:
            raise ValueError(
                f"{question_id}: {message}"
            )

        columns, rows = execute_sql(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )

        rows = list(rows)

        assert columns == question["expected_columns"], (
            f"{question_id}: unexpected columns {columns}"
        )

        print("Columns:", columns)
        print("Row count:", len(rows))

        for row in rows:
            print(row)

        known_answer = question.get("known_answer")

        if known_answer is not None:

            comparison = compare_results(
                question["expected_columns"],
                known_answer,
                columns,
                rows,
                order_sensitive=question["order_sensitive"],
            )

            assert comparison["correct"], (
                f"{question_id}: {comparison}"
            )

            independently_checked += 1

            verification_status = "known_answer_matched"

            print("PASS: Known answer matched.")

        else:

            verification_status = "manual_review_required"

            print("REVIEW: Confirm business correctness.")

        records.append({
            "id": question_id,
            "category": question["category"],
            "columns": columns,
            "rows": [
                [encode_value(value) for value in row]
                for row in rows
            ],
            "row_count": len(rows),
            "order_sensitive": question["order_sensitive"],
            "verification_status": verification_status,
        })

    payload = {
        "dataset_sha256": dataset_hash,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_questions": len(records),
        "known_answers_matched": independently_checked,
        "manual_review_required": (
            len(records) - independently_checked
        ),
        "results": records,
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_PATH.write_text(
        json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
    )

    print("\n" + "=" * 60)
    print("GROUND-TRUTH EXECUTION COMPLETE")
    print("=" * 60)

    print("Queries executed:", len(records))

    print(
        "Known answers matched:",
        independently_checked,
    )

    print(
        "Manual reviews required:",
        len(records) - independently_checked,
    )

    print("Dataset SHA-256:", dataset_hash)
    print("Saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    verify_ground_truth()
