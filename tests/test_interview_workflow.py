import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from interviewiq.gemini import GeminiQuotaError


def _interview_app(index: int, question_count: int = 5) -> AppTest:
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=10).run()
    state = app.session_state
    state["page"] = "interview"
    state["round"] = {
        "category": "python",
        "difficulty": "beginner",
        "question_count": question_count,
    }
    state["questions"] = [
        {
            "id": f"python-beginner-{number}",
            "prompt": f"Question {number}?",
            "notes": ["Consider a relevant example."],
            "question_type": "conceptual",
        }
        for number in range(1, question_count + 1)
    ]
    state["answers"] = {
        f"python-beginner-{number}": "" for number in range(1, question_count + 1)
    }
    state["index"] = index
    state["notes_visible"] = {}
    state["generation_error"] = None
    state["final_report"] = None
    state["final_report_error"] = None
    return app.run()


def _mock_report(
    questions: list[dict],
    answers: dict,
    category_id: str,
    follow_up_questions: dict | None = None,
    follow_up_answers: dict | None = None,
    difficulty_id: str = "beginner",
    role_name: str = "",
    role_style: str = "auto",
) -> dict:
    follow_up_questions = follow_up_questions or {}
    follow_up_answers = follow_up_answers or {}
    question_feedback = []
    for number, question in enumerate(questions, start=1):
        answer = (answers.get(question["id"]) or "").strip()
        score = 80 if answer else 0
        question_feedback.append(
            {
                "question_number": number,
                "question_id": question["id"],
                "question_type": question["question_type"],
                "answered": bool(answer),
                "score": score,
                "correctness_score": score,
                "relevance_score": score,
                "completeness_score": score,
                "communication_score": score,
                "feedback": (
                    "The answer addresses the question."
                    if answer
                    else "Not answered. No credit was awarded."
                ),
                "strengths": ["Relevant response." if answer else "No answer submitted."],
                "mistakes_and_missing_concepts": [
                    "Add an example." if answer else "No answer was submitted."
                ],
                "suggestions": [
                    "Explain one example." if answer else "Prepare an answer."
                ],
                "role_specific_evaluation": [
                    "The answer shows role-relevant reasoning."
                    if answer
                    else "No answer to assess against role criteria."
                ],
                "follow_up_question": follow_up_questions.get(
                    question["id"], "No follow-up challenge was generated."
                ),
                "follow_up_score": 70 if follow_up_answers.get(question["id"]) else 0,
                "follow_up_feedback": (
                    "The response addresses the follow-up."
                    if follow_up_answers.get(question["id"])
                    else "No follow-up answer was submitted."
                ),
                "follow_up_answered": bool(follow_up_answers.get(question["id"])),
                "improved_model_answer": "A stronger answer with a relevant example.",
                "improved_answer_explanation": "It gives a reasoned explanation.",
                "what_was_missing_or_incorrect": "The original answer needed an example.",
                "why_improved_answer_is_stronger": "It explains the idea in context.",
            }
        )
    return {
        "overall_score": round(
            sum(item["score"] for item in question_feedback) / len(question_feedback)
        ),
        "question_feedback": question_feedback,
        "strengths": ["Answers were relevant."],
        "mistakes_and_missing_concepts": ["Some answers need examples."],
        "areas_for_improvement": ["Add examples."],
        "preparation_recommendations": ["Practice concise explanations."],
    }


class InterviewWorkflowTests(unittest.TestCase):
    def test_welcome_dashboard_shows_tracks_difficulty_and_start_action(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path), default_timeout=10).run()
        button_labels = [button.label for button in app.button]
        page_text = "\n".join(item.value for item in app.markdown)

        self.assertIn("Interview", page_text)
        self.assertIn("follow-up based on your answer", page_text)
        self.assertIn("Computer Science", page_text)
        self.assertIn("Finance and Accounting", page_text)
        self.assertIn("HR and Recruitment", page_text)
        self.assertIn("Custom Role", page_text)
        self.assertIn("Start Interview", button_labels)
        self.assertIn("Choose Intermediate", button_labels)
        self.assertIn("Choose Advanced", button_labels)
        self.assertIn("Choose 10", button_labels)
        self.assertIn("Choose 15", button_labels)
        next(
            button
            for button in app.button
            if button.key == "choose_domain_computer_science"
        ).click().run()
        self.assertEqual(app.session_state["domain_id"], "computer_science")
        self.assertEqual(app.session_state["category"], "python")
        specialization = next(
            widget for widget in app.selectbox if widget.label == "Specialization"
        )
        self.assertIn("Python", specialization.options)
        self.assertIn("Java", specialization.options)
        next(
            button
            for button in app.button
            if button.label == "Choose Intermediate"
        ).click().run()
        self.assertEqual(app.session_state["difficulty"], "intermediate")
        next(button for button in app.button if button.label == "Choose 10").click().run()
        self.assertEqual(app.session_state["question_count"], 10)
        next(button for button in app.button if button.label == "Choose 15").click().run()
        self.assertEqual(app.session_state["question_count"], 15)
        self.assertFalse(
            next(button for button in app.button if button.label == "Start Interview").disabled
        )
        self.assertFalse(app.exception)

    def test_ten_question_round_submits_and_renders_full_report(self):
        app = _interview_app(index=9, question_count=10)
        self.assertIn("Question 10", "\n".join(item.value for item in app.markdown))
        self.assertIn(
            "Submit Interview & Get Final Feedback",
            [button.label for button in app.button],
        )
        app.text_area[0].set_value("A list is mutable.").run()

        with patch(
            "interviewiq.ui.interview.generate_follow_up_question",
            return_value="How would you validate that answer?",
        ), patch(
            "interviewiq.ui.interview.generate_final_interview_report",
            side_effect=_mock_report,
        ) as generate_report:
            next(
                button
                for button in app.button
                if button.label == "Submit Interview & Get Final Feedback"
            ).click().run()

        generate_report.assert_called_once()
        self.assertEqual(len(generate_report.call_args.kwargs["questions"]), 10)
        self.assertEqual(app.session_state["page"], "summary")
        self.assertFalse(app.exception)

    def test_follow_up_quota_error_preserves_answer_and_offers_retry(self):
        app = _interview_app(index=0)
        app.text_area[0].set_value("A list is mutable.").run()

        with patch(
            "interviewiq.ui.interview.generate_follow_up_question",
            side_effect=GeminiQuotaError("Gemini quota reached."),
        ):
            next(button for button in app.button if button.label == "Save Answer").click().run()

        self.assertEqual(
            app.session_state["answers"]["python-beginner-1"],
            "A list is mutable.",
        )
        self.assertIn(
            "Gemini quota reached.",
            app.session_state["follow_up_errors"]["python-beginner-1"],
        )
        self.assertIn("Retry Follow-up Generation", [button.label for button in app.button])
        self.assertFalse(app.exception)

    def test_saving_answer_generates_follow_up_and_saves_follow_up_response(self):
        app = _interview_app(index=0)
        app.text_area[0].set_value("A list is mutable.").run()

        with patch(
            "interviewiq.ui.interview.generate_follow_up_question",
            return_value="How would you avoid changing the original list?",
        ) as generate_follow_up:
            next(button for button in app.button if button.label == "Save Answer").click().run()

        generate_follow_up.assert_called_once()
        self.assertTrue(
            any(widget.label == "Your follow-up answer" for widget in app.text_area)
        )
        follow_up_box = next(
            widget for widget in app.text_area if widget.label == "Your follow-up answer"
        )
        follow_up_box.set_value("Use a copy before making changes.").run()
        next(button for button in app.button if button.label == "Next Question").click().run()
        self.assertEqual(
            app.session_state["follow_up_answers"]["python-beginner-1"],
            "Use a copy before making changes.",
        )
        self.assertEqual(
            app.session_state["follow_up_questions"]["python-beginner-1"],
            "How would you avoid changing the original list?",
        )
        self.assertFalse(app.exception)

    def test_answers_can_be_saved_and_navigated_without_per_answer_evaluation(self):
        app = _interview_app(index=0)
        labels = [button.label for button in app.button]
        self.assertIn("Save Answer", labels)
        self.assertIn("Next Question", labels)
        self.assertNotIn("Evaluate Answer", labels)
        self.assertNotIn("Submit Interview & Get Final Feedback", labels)

        app.text_area[0].set_value("A list is mutable.").run()
        with patch(
            "interviewiq.ui.interview.generate_follow_up_question",
            return_value="How would you handle an edge case?",
        ) as generate_follow_up:
            next(
                button for button in app.button if button.label == "Save Answer"
            ).click().run()
        generate_follow_up.assert_called_once()
        self.assertEqual(
            app.session_state["answers"]["python-beginner-1"],
            "A list is mutable.",
        )
        next(
            button for button in app.button if button.label == "Next Question"
        ).click().run()
        self.assertEqual(app.session_state["index"], 1)
        self.assertFalse(app.exception)

    def test_final_submit_generates_and_displays_one_complete_report(self):
        app = _interview_app(index=4)
        app.text_area[0].set_value("A list is mutable.").run()
        labels = [button.label for button in app.button]
        self.assertIn("Submit Interview & Get Final Feedback", labels)
        self.assertNotIn("Evaluate Answer", labels)

        with patch(
            "interviewiq.ui.interview.generate_follow_up_question",
            return_value="Can you give an example?",
        ) as generate_follow_up, patch(
            "interviewiq.ui.interview.generate_final_interview_report",
            side_effect=_mock_report,
        ) as generate_report:
            next(button for button in app.button if button.label == "Save Answer").click().run()
            next(
                widget
                for widget in app.text_area
                if widget.label == "Your follow-up answer"
            ).set_value("I would use a concrete example.").run()
            next(
                button
                for button in app.button
                if button.label == "Submit Interview & Get Final Feedback"
            ).click().run()

        generate_follow_up.assert_called_once()
        generate_report.assert_called_once()
        self.assertEqual(len(generate_report.call_args.kwargs["questions"]), 5)
        self.assertEqual(
            generate_report.call_args.kwargs["answers"]["python-beginner-5"],
            "A list is mutable.",
        )
        self.assertEqual(
            generate_report.call_args.kwargs["follow_up_questions"][
                "python-beginner-5"
            ],
            "Can you give an example?",
        )
        self.assertEqual(
            generate_report.call_args.kwargs["follow_up_answers"][
                "python-beginner-5"
            ],
            "I would use a concrete example.",
        )
        self.assertEqual(generate_report.call_args.kwargs["difficulty_id"], "beginner")
        self.assertEqual(app.session_state["page"], "summary")
        self.assertTrue(
            any("Final interview feedback" in item.value for item in app.markdown)
        )
        self.assertTrue(
            any("YOUR INTERVIEW SCORE" in item.value for item in app.markdown)
        )
        self.assertFalse(app.exception)

    def test_cached_final_report_does_not_offer_another_submission(self):
        app = _interview_app(index=4)
        app.text_area[0].set_value("A list is mutable.").run()
        report = _mock_report(
            app.session_state["questions"],
            {"python-beginner-5": "A list is mutable."},
            "python",
        )
        from interviewiq.state import interview_signature

        answers = dict(app.session_state["answers"])
        answers["python-beginner-5"] = "A list is mutable."
        app.session_state["answers"] = answers
        app.session_state["final_report"] = {
            "signature": interview_signature(
                "python", app.session_state["questions"], answers
            ),
            "report": report,
        }
        app.run()
        submit_button = next(
            button
            for button in app.button
            if button.label == "Submit Interview & Get Final Feedback"
        )
        self.assertTrue(submit_button.disabled)
        self.assertIn("View Final Feedback", [button.label for button in app.button])


if __name__ == "__main__":
    unittest.main()
