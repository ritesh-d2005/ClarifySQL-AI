
import json
from pathlib import Path


BENCHMARK_FILE = Path(__file__).parent / "questions.json"


def load_benchmark():
    with open(BENCHMARK_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_benchmark(questions):
    required_fields = {
        "id",
        "question",
        "is_ambiguous",
        "ambiguity_type",
        "clarification_question"
    }

    seen_ids = set()

    for question in questions:
        question_id = question.get("id")

        # Check required fields
        missing_fields = required_fields - question.keys()

        if missing_fields:
            raise ValueError(
                f"Question {question_id} is missing: {missing_fields}"
            )

        # Check unique IDs
        if question_id in seen_ids:
            raise ValueError(f"Duplicate question ID: {question_id}")

        seen_ids.add(question_id)

        # Check question text
        if not isinstance(question["question"], str) or not question["question"].strip():
            raise ValueError(f"Question {question_id} has empty question text")

        # Check ambiguity flag
        if not isinstance(question["is_ambiguous"], bool):
            raise ValueError(
                f"Question {question_id}: is_ambiguous must be true or false"
            )

        if question["is_ambiguous"]:

            # Ambiguous questions need a clarification question
            if not question["ambiguity_type"]:
                raise ValueError(
                    f"Question {question_id} needs an ambiguity type"
                )

            if not question["clarification_question"]:
                raise ValueError(
                    f"Question {question_id} needs a clarification question"
                )

            # Check possible interpretations
            interpretations = question.get("expected_interpretations")

            if not isinstance(interpretations, list) or len(interpretations) < 2:
                raise ValueError(
                    f"Question {question_id} needs at least two interpretations"
                )

            answers_seen = set()

            for interpretation in interpretations:
                if not interpretation.get("answer"):
                    raise ValueError(
                        f"Question {question_id} has an interpretation without an answer"
                    )

                if not interpretation.get("reference_sql"):
                    raise ValueError(
                        f"Question {question_id} has an interpretation without reference SQL"
                    )

                answer = interpretation["answer"].strip().lower()

                if answer in answers_seen:
                    raise ValueError(
                        f"Question {question_id} has duplicate interpretation: {answer}"
                    )

                answers_seen.add(answer)

        else:

            # Unambiguous questions need reference SQL
            if not question.get("reference_sql"):
                raise ValueError(
                    f"Question {question_id} needs reference SQL"
                )

            if question["ambiguity_type"] is not None:
                raise ValueError(
                    f"Question {question_id} should not have an ambiguity type"
                )

            if question["clarification_question"] is not None:
                raise ValueError(
                    f"Question {question_id} should not have a clarification question"
                )


def main():
    questions = load_benchmark()

    validate_benchmark(questions)

    total = len(questions)
    ambiguous = sum(q["is_ambiguous"] for q in questions)
    unambiguous = total - ambiguous

    total_interpretations = sum(
        len(q.get("expected_interpretations", []))
        for q in questions
    )

    print("Benchmark validation successful!")

    print("\nBenchmark Summary")
    print("-----------------")
    print(f"Total questions: {total}")
    print(f"Unambiguous questions: {unambiguous}")
    print(f"Ambiguous questions: {ambiguous}")
    print(f"Expected interpretations: {total_interpretations}")


if __name__ == "__main__":
    main()
