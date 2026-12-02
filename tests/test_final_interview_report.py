import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from pydantic import ValidationError

from interviewiq.gemini import (
    FinalInterviewReport,
    FinalQuestionFeedback,
    GeneratedFollowUp,
    GeminiInputError,
    GeminiQuotaError,
    GeminiServiceError,
    _build_final_interview_prompt,
    generate_final_interview_report,
    generate_follow_up_question,
)
from interviewiq.state import interview_signature


def _feedback(question_number: int, score: int) -> FinalQuestionFeedback:
    return FinalQuestionFeedback(
        question_number=question_number,
        score=score,
        correctness_score=score,
        relevance_score=score,
        completeness_score=score,
        communication_score=score,
        feedback="A relevant answer with room to add detail.",
        strengths=["The main idea is relevant."],
        mistakes_and_missing_concepts=["An example was missing."],
        suggestions=["Add a concrete example."],
        role_specific_evaluation=["The response applies a relevant role-specific principle."],
        follow_up_question="How would you handle an edge case?",
        follow_up_score=75,
        follow_up_feedback="The follow-up answer shows applied reasoning.",
        improved_model_answer="A clear answer with an example.",
        improved_answer_explanation="The example applies the concept and notes its tradeoffs.",
        what_was_missing_or_incorrect="The original answer did not include an example.",
        why_improved_answer_is_stronger="It connects the concept to a practical case.",
    )


def _report(*scores: int) -> FinalInterviewReport:
    return FinalInterviewReport(
        overall_score=99,
        question_feedback=[
            _feedback(number, score) for number, score in enumerate(scores, start=1)
        ],
        strengths=["The answered question was relevant."],
        mistakes_and_missing_concepts=["Some examples were missing."],
        areas_for_improvement=["Explain edge cases."],
        preparation_recommendations=["Practice explaining tradeoffs."],
    )


class FinalInterviewReportTests(unittest.TestCase):
    def test_final_report_schema_accepts_ten_and_fifteen_question_rounds(self):
        for question_count in (10, 15):
            with self.subTest(question_count=question_count):
                response = _report(*range(60, 60 + question_count))
                client = SimpleNamespace(
                    models=SimpleNamespace(
                        generate_content=Mock(
                            return_value=SimpleNamespace(parsed=response)
                        )
                    )
                )
                questions = [
                    {
                        "id": f"python-beginner-{number}",
                        "prompt": f"Question {number}?",
                        "question_type": "conceptual",
                    }
                    for number in range(1, question_count + 1)
                ]
                answers = {
                    question["id"]: "A concise answer." for question in questions
                }
                with patch(
                    "interviewiq.gemini.get_api_key", return_value="test-key"
                ), patch("interviewiq.gemini._create_client", return_value=client):
                    result = generate_final_interview_report(
                        questions, answers, "python"
                    )

                self.assertEqual(len(result["question_feedback"]), question_count)
                self.assertEqual(
                    result["question_feedback"][-1]["question_number"],
                    question_count,
                )
                self.assertEqual(
                    result["question_feedback"][-1]["question_id"],
                    f"python-beginner-{question_count}",
                )

    def test_submits_all_answers_and_marks_blank_questions_zero(self):
        response = _report(80, 100)
        generate_content = Mock(
            return_value=SimpleNamespace(parsed=response)
        )
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )
        questions = [
            {
                "id": "python-beginner-1",
                "prompt": "What is a list?",
                "question_type": "conceptual",
                "notes": ["A list is mutable."],
            },
            {
                "id": "python-beginner-2",
                "prompt": "Write a function to count words.",
                "question_type": "coding",
                "sample_input": '"hello world"',
                "expected_output": "2",
                "constraints": ["At most 1000 characters."],
                "notes": ["Split the input on whitespace."],
            },
        ]
        answers = {
            "python-beginner-1": "A list is a mutable sequence.",
            "python-beginner-2": " ",
        }

        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_final_interview_report(questions, answers, "python")

        request = generate_content.call_args.kwargs
        self.assertIn("A list is a mutable sequence.", request["contents"])
        self.assertIn('"is_answered": false', request["contents"])
        self.assertIn("Do not execute code", request["contents"])
        self.assertEqual(request["config"].response_schema, FinalInterviewReport)
        self.assertEqual(result["overall_score"], 40)
        self.assertEqual(result["question_feedback"][0]["score"], 80)
        self.assertFalse(result["question_feedback"][1]["answered"])
        self.assertEqual(result["question_feedback"][1]["score"], 0)
        self.assertEqual(
            result["question_feedback"][1]["feedback"],
            "Not answered. No credit was awarded.",
        )
        self.assertIn("improved_model_answer", result["question_feedback"][0])
        self.assertEqual(
            result["question_feedback"][1]["improved_model_answer"],
            "Not generated because the main question was unanswered.",
        )
        self.assertEqual(result["question_feedback"][0]["follow_up_score"], 0)

    def test_prompt_includes_hr_guidance_and_follow_up_answers(self):
        prompt = _build_final_interview_prompt(
            [
                {"id": "hr-1", "prompt": "Tell me about teamwork.", "question_type": "behavioral"},
                {"id": "hr-2", "prompt": "How do you handle conflict?", "question_type": "situational"},
            ],
            {"hr-1": "I coordinated a group project.", "hr-2": ""},
            "hr",
            {"hr-1": "What did you learn from the experience?"},
            {"hr-1": "I learned to clarify roles early."},
            "intermediate",
        )
        self.assertIn("assess communication, relevance, credibility, and response quality", prompt)
        self.assertIn("Tell me about teamwork.", prompt)
        self.assertIn("How do you handle conflict?", prompt)
        self.assertIn("I coordinated a group project.", prompt)
        self.assertIn("What did you learn from the experience?", prompt)
        self.assertIn("I learned to clarify roles early.", prompt)
        self.assertIn("Intermediate", prompt)
        self.assertIn("improved model answer", prompt)

    def test_role_specific_prompt_uses_domain_and_evaluation_criteria(self):
        prompt = _build_final_interview_prompt(
            [
                {
                    "id": "finance_accounting-1",
                    "prompt": "Calculate operating profit.",
                    "question_type": "numerical",
                }
            ],
            {"finance_accounting-1": "Operating profit is $20,000."},
            "finance_accounting",
            difficulty_id="advanced",
        )
        self.assertIn("Career domain: Finance and Accounting", prompt)
        self.assertIn("Interview approach: finance", prompt)
        self.assertIn("calculation or analytical accuracy", prompt)
        self.assertIn('"question_type": "numerical"', prompt)

        custom_prompt = _build_final_interview_prompt(
            [{"id": "custom-1", "prompt": "How would you deliver a feature?", "question_type": "coding"}],
            {"custom-1": "I would break the work into tasks."},
            "custom_role",
            difficulty_id="intermediate",
            role_name="Frontend Developer",
            role_style="auto",
        )
        self.assertIn("Selected specialization or role: Frontend Developer", custom_prompt)
        self.assertIn("Interview approach: programming", custom_prompt)
        self.assertIn("edge cases", custom_prompt)

    def test_follow_up_is_grounded_in_answer_and_difficulty(self):
        response = GeneratedFollowUp(
            question="What would you change if the input contained duplicate values?"
        )
        generate_content = Mock(return_value=SimpleNamespace(parsed=response))
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )
        question = {
            "prompt": "Write code that counts unique values.",
            "question_type": "coding",
            "sample_input": "[1, 2, 2]",
            "expected_output": "2",
            "constraints": ["Input has at most 1000 items."],
        }
        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_follow_up_question(
                question, "I would use a set.", "python", "advanced"
            )
        prompt = generate_content.call_args.kwargs["contents"]
        self.assertEqual(
            result,
            "What would you change if the input contained duplicate values?",
        )
        self.assertIn("I would use a set.", prompt)
        self.assertIn("Advanced", prompt)
        self.assertIn("edge case", prompt)
        self.assertEqual(
            generate_content.call_args.kwargs["config"].response_schema,
            GeneratedFollowUp,
        )

    def test_blank_follow_up_request_does_not_read_api_key(self):
        with patch("interviewiq.gemini.get_api_key") as get_api_key:
            with self.assertRaises(GeminiInputError):
                generate_follow_up_question(
                    {"prompt": "Question?"}, "  ", "python", "beginner"
                )
        get_api_key.assert_not_called()

    def test_empty_round_is_rejected_without_reading_api_key(self):
        with patch("interviewiq.gemini.get_api_key") as get_api_key:
            with self.assertRaises(GeminiInputError):
                generate_final_interview_report([], {}, "python")
        get_api_key.assert_not_called()

    def test_invalid_or_incomplete_gemini_report_is_rejected(self):
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=Mock(
                    return_value=SimpleNamespace(parsed={"overall_score": 101})
                )
            )
        )
        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            with self.assertRaises(GeminiServiceError):
                generate_final_interview_report(
                    [{"id": "q1", "prompt": "Question?"}],
                    {"q1": "Answer"},
                    "python",
                )

        with self.assertRaises(ValidationError):
            _feedback(1, 101)

    def test_quota_error_is_reported_without_exposing_provider_details(self):
        class QuotaClientError(Exception):
            code = 429
            status = "RESOURCE_EXHAUSTED"

        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=Mock(side_effect=QuotaClientError("quota exceeded"))
            )
        )
        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ), patch("interviewiq.gemini.errors.ClientError", QuotaClientError):
            with self.assertRaises(GeminiQuotaError) as error:
                generate_final_interview_report(
                    [{"id": "q1", "prompt": "Question?"}],
                    {"q1": "Answer"},
                    "python",
                )
        self.assertIn("quota", str(error.exception).lower())
        self.assertNotIn("test-key", str(error.exception))

    def test_final_report_logs_provider_error_with_credentials_redacted(self):
        class BadRequestError(Exception):
            code = 400
            status = "INVALID_ARGUMENT"

        api_key = "AIzaSyTestCredentialThatMustNotAppearInLogs1234567890"
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=Mock(
                    side_effect=BadRequestError(
                        f"invalid schema; api_key={api_key}; password=hidden-secret"
                    )
                )
            )
        )

        with patch("interviewiq.gemini.get_api_key", return_value=api_key), patch(
            "interviewiq.gemini._create_client", return_value=client
        ), patch("interviewiq.gemini.errors.ClientError", BadRequestError):
            with self.assertLogs("interviewiq.gemini", level="ERROR") as captured:
                with self.assertRaises(GeminiServiceError):
                    generate_final_interview_report(
                        [{"id": "q1", "prompt": "Question?"}],
                        {"q1": "Answer"},
                        "python",
                    )

        logged_output = "\n".join(captured.output)
        self.assertIn("INVALID_ARGUMENT", logged_output)
        self.assertIn("invalid schema", logged_output)
        self.assertNotIn(api_key, logged_output)
        self.assertNotIn("hidden-secret", logged_output)

    def test_submission_signature_changes_when_an_answer_changes(self):
        questions = [{"id": "q1", "prompt": "Question?", "question_type": "conceptual"}]
        original = interview_signature("python", questions, {"q1": "First answer"})
        edited = interview_signature("python", questions, {"q1": "Edited answer"})
        self.assertNotEqual(original, edited)
        self.assertEqual(
            original,
            interview_signature("python", questions, {"q1": " First answer "}),
        )
        with_follow_up = interview_signature(
            "python",
            questions,
            {"q1": "First answer"},
            {"q1": "Why?"},
            {"q1": "Because."},
        )
        changed_follow_up = interview_signature(
            "python",
            questions,
            {"q1": "First answer"},
            {"q1": "Why?"},
            {"q1": "I changed my answer."},
        )
        self.assertNotEqual(with_follow_up, changed_follow_up)


if __name__ == "__main__":
    unittest.main()
