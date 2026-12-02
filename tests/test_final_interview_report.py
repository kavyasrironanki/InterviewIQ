import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from interviewiq.gemini import (
    FinalQuestionNarrative,
    FinalReportNarrative,
    GeneratedFollowUp,
    GeminiConfigError,
    GeminiInputError,
    _build_final_interview_prompt,
    _final_interview_report_response_schema,
    generate_final_interview_report,
    generate_follow_up_question,
)
from interviewiq.report import build_local_final_interview_report
from interviewiq.state import interview_signature


def _narrative(question_ids: list[str]) -> FinalReportNarrative:
    return FinalReportNarrative(
        question_feedback=[
            FinalQuestionNarrative(
                question_id=question_id,
                feedback="The response has a clear central idea.",
                strengths=["The answer addresses the question."],
                mistakes_and_missing_concepts=["Add more supporting detail."],
                suggestions=["Explain the reasoning step by step."],
                role_specific_evaluation=["The answer applies to the selected role."],
                follow_up_feedback="The follow-up gives a relevant example.",
                improved_model_answer="A stronger answer with supporting detail.",
                improved_answer_explanation="The explanation connects the details.",
                what_was_missing_or_incorrect="Additional supporting detail.",
                why_improved_answer_is_stronger="It explains the reasoning clearly.",
            )
            for question_id in question_ids
        ],
        strengths=["The answers address the core questions."],
        mistakes_and_missing_concepts=["Some supporting details were missing."],
        areas_for_improvement=["Explain the reasoning more fully."],
        preparation_recommendations=["Practice with concrete examples."],
    )


class FinalInterviewReportTests(unittest.TestCase):
    def test_final_report_schema_is_simple_and_contains_narrative_fields_only(self):
        schema = _final_interview_report_response_schema()

        def assert_simple_schema(node):
            self.assertLessEqual(
                set(node),
                {"type", "properties", "items", "required"},
            )
            if node["type"] == "object":
                for property_schema in node["properties"].values():
                    assert_simple_schema(property_schema)
            elif node["type"] == "array":
                assert_simple_schema(node["items"])

        self.assertEqual(schema["type"], "object")
        self.assertEqual(
            set(schema["properties"]),
            set(FinalReportNarrative.model_fields),
        )
        self.assertNotIn("overall_score", schema["properties"])
        question_feedback = schema["properties"]["question_feedback"]
        self.assertEqual(question_feedback["type"], "array")
        self.assertEqual(
            set(question_feedback["items"]["properties"]),
            set(FinalQuestionNarrative.model_fields),
        )
        self.assertNotIn("score", question_feedback["items"]["properties"])
        assert_simple_schema(schema)

    def test_local_score_uses_documented_reference_point_coverage(self):
        report = build_local_final_interview_report(
            [
                {
                    "id": "q1",
                    "prompt": "Describe a list.",
                    "notes": ["Mutable sequence", "Preserves insertion order"],
                }
            ],
            {"q1": "A mutable sequence."},
        )

        self.assertEqual(report["overall_score"], 50)
        self.assertEqual(report["question_feedback"][0]["score"], 50)
        self.assertIn("keyword matching", report["score_method"])
        self.assertIn("not a semantic correctness grade", report["score_method"])
        self.assertIn(
            "Keyword evidence not found for: Preserves insertion order",
            report["question_feedback"][0]["mistakes_and_missing_concepts"],
        )

    def test_incomplete_answers_and_follow_up_are_reported_without_quality_claims(self):
        report = build_local_final_interview_report(
            [
                {"id": "q1", "prompt": "Question one?", "notes": ["Core concept"]},
                {"id": "q2", "prompt": "Question two?", "notes": ["Another concept"]},
            ],
            {"q1": "The core concept is important.", "q2": "  "},
            {"q1": "Can you give an example?"},
            {"q1": "For example, ..."},
        )

        self.assertEqual(report["overall_score"], 50)
        self.assertEqual(report["answered_count"], 1)
        self.assertTrue(report["question_feedback"][0]["follow_up_answered"])
        self.assertIsNone(report["question_feedback"][0]["follow_up_score"])
        self.assertIn(
            "does not grade its content",
            report["question_feedback"][0]["follow_up_feedback"],
        )
        self.assertFalse(report["question_feedback"][1]["answered"])
        self.assertEqual(report["question_feedback"][1]["score"], 0)
        self.assertEqual(
            report["question_feedback"][1]["feedback"],
            "Not answered. No credit was awarded.",
        )

    def test_report_is_available_when_gemini_key_is_unavailable(self):
        questions = [
            {"id": "q1", "prompt": "Question?", "notes": ["Important concept"]}
        ]
        with patch(
            "interviewiq.gemini.get_api_key",
            side_effect=GeminiConfigError("No API key configured."),
        ), patch("interviewiq.gemini._create_client") as create_client:
            report = generate_final_interview_report(
                questions, {"q1": "Important concept"}, "python"
            )

        self.assertEqual(report["feedback_source"], "local")
        self.assertEqual(report["overall_score"], 100)
        self.assertEqual(len(report["question_feedback"]), 1)
        create_client.assert_not_called()

    def test_normal_generation_adds_gemini_narrative_without_changing_scores(self):
        questions = [
            {
                "id": "q1",
                "prompt": "Describe a list.",
                "notes": ["Mutable sequence", "Preserves insertion order"],
            },
            {"id": "q2", "prompt": "Describe a tuple.", "notes": ["Immutable sequence"]},
        ]
        response = _narrative(["q1", "q2"])
        generate_content = Mock(
            return_value=SimpleNamespace(parsed=response)
        )
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )
        with patch(
            "interviewiq.gemini.get_api_key", return_value="test-key"
        ), patch("interviewiq.gemini._create_client", return_value=client):
            report = generate_final_interview_report(
                questions,
                {"q1": "A mutable sequence.", "q2": ""},
                "python",
            )

        self.assertEqual(report["feedback_source"], "gemini")
        self.assertEqual(report["overall_score"], 25)
        self.assertEqual(report["question_feedback"][0]["score"], 50)
        self.assertEqual(report["question_feedback"][0]["feedback"], response.question_feedback[0].feedback)
        self.assertEqual(report["question_feedback"][1]["score"], 0)
        self.assertFalse(report["question_feedback"][1]["answered"])
        self.assertIn("Python calculates", generate_content.call_args.kwargs["contents"])
        self.assertEqual(
            generate_content.call_args.kwargs["config"].response_schema,
            _final_interview_report_response_schema(),
        )

    def test_unanswered_round_needs_no_api_key(self):
        with patch("interviewiq.gemini.get_api_key") as get_api_key:
            report = generate_final_interview_report(
                [{"id": "q1", "prompt": "Question?"}], {"q1": " "}, "python"
            )

        get_api_key.assert_not_called()
        self.assertEqual(report["feedback_source"], "local")
        self.assertEqual(report["overall_score"], 0)
        self.assertEqual(report["question_feedback"][0]["score"], 0)

    def test_unexpected_gemini_response_falls_back_to_local_report(self):
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=Mock(
                    return_value=SimpleNamespace(parsed={"unexpected": "shape"})
                )
            )
        )
        with patch(
            "interviewiq.gemini.get_api_key", return_value="test-key"
        ), patch("interviewiq.gemini._create_client", return_value=client):
            report = generate_final_interview_report(
                [{"id": "q1", "prompt": "Question?", "notes": ["Relevant detail"]}],
                {"q1": "Relevant detail"},
                "python",
            )

        self.assertEqual(report["feedback_source"], "local")
        self.assertEqual(report["overall_score"], 100)

    def test_provider_error_logs_are_redacted_and_local_report_is_returned(self):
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
        with patch(
            "interviewiq.gemini.get_api_key", return_value=api_key
        ), patch("interviewiq.gemini._create_client", return_value=client), patch(
            "interviewiq.gemini.errors.ClientError", BadRequestError
        ):
            with self.assertLogs("interviewiq.gemini", level="ERROR") as captured:
                report = generate_final_interview_report(
                    [{"id": "q1", "prompt": "Question?", "notes": ["Relevant detail"]}],
                    {"q1": "Relevant detail"},
                    "python",
                )

        logged_output = "\n".join(captured.output)
        self.assertEqual(report["feedback_source"], "local")
        self.assertIn("INVALID_ARGUMENT", logged_output)
        self.assertIn("invalid schema", logged_output)
        self.assertNotIn(api_key, logged_output)
        self.assertNotIn("hidden-secret", logged_output)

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
