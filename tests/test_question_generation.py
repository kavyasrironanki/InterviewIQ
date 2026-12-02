import unittest
from types import SimpleNamespace
from unittest.mock import patch

from interviewiq.gemini import (
    GeneratedQuestion,
    _build_prompts,
    _is_similar_to_previous,
    generate_interview_question,
)
from interviewiq.config import INTERVIEW_LENGTHS, SPECIALIZATIONS, get_difficulty
from interviewiq.questions import get_questions, get_question_type


class QuestionGenerationTests(unittest.TestCase):
    def test_all_categories_and_difficulties_have_complete_fallback_rounds(self):
        technical_types = [
            "conceptual",
            "coding",
            "scenario",
            "problem-solving",
            "conceptual",
        ]
        hr_types = ["behavioral", "situational", "behavioral", "situational", "behavioral"]

        for category_info in SPECIALIZATIONS:
            category = category_info.id
            for difficulty in ("beginner", "intermediate", "advanced"):
                with self.subTest(category=category, difficulty=difficulty):
                    questions = get_questions(
                        category,
                        difficulty,
                        "Practice Role" if category == "custom_role" else "",
                        "professional",
                    )
                    self.assertEqual(len(questions), 5)
                    expected_types = [
                        get_question_type(
                            category,
                            number,
                            "Practice Role" if category == "custom_role" else "",
                            "professional",
                        )
                        for number in range(1, 6)
                    ]
                    if category == "python":
                        self.assertEqual(expected_types, technical_types)
                    if category == "hr":
                        self.assertEqual(expected_types, hr_types)
                    self.assertEqual(
                        [question["question_type"] for question in questions],
                        expected_types,
                    )
                    self.assertEqual(
                        len({question["prompt"] for question in questions}),
                        len(questions),
                    )
                    coding_questions = [
                        question
                        for question in questions
                        if question["question_type"] == "coding"
                    ]
                    if "coding" in expected_types:
                        self.assertEqual(len(coding_questions), expected_types.count("coding"))
                        self.assertTrue(coding_questions[0]["sample_input"])
                        self.assertTrue(coding_questions[0]["expected_output"])
                        self.assertTrue(coding_questions[0]["constraints"])
                    else:
                        self.assertEqual(coding_questions, [])

    def test_gemini_prompt_requests_scheduled_type_and_difficulty(self):
        for category_info in SPECIALIZATIONS:
            category = category_info.id
            for difficulty in ("beginner", "intermediate", "advanced"):
                with self.subTest(category=category, difficulty=difficulty):
                    _, prompt = _build_prompts(category, difficulty, 2, ())
                    expected_type = get_question_type(category, 2)
                    self.assertIn(
                        f"Difficulty: {get_difficulty(difficulty).label}", prompt
                    )
                    self.assertIn(f"Required question type: {expected_type}", prompt)

    def test_gemini_generation_is_wired_for_each_category(self):
        for category_info in SPECIALIZATIONS:
            category = category_info.id
            expected_type = get_question_type(category, 2)
            generated = GeneratedQuestion(
                question_type=expected_type,
                prompt="A representative interview question?",
                notes=["First point", "Second point", "Third point"],
                sample_input="input" if expected_type == "coding" else "",
                expected_output="output" if expected_type == "coding" else "",
                constraints=["A sample constraint"] if expected_type == "coding" else [],
            )
            client = SimpleNamespace(
                models=SimpleNamespace(
                    generate_content=unittest.mock.Mock(
                        return_value=SimpleNamespace(parsed=generated)
                    )
                )
            )
            with self.subTest(category=category), patch(
                "interviewiq.gemini.get_api_key", return_value="test-key"
            ), patch("interviewiq.gemini._create_client", return_value=client):
                result = generate_interview_question(
                    category_id=category,
                    difficulty_id="beginner",
                    question_number=2,
                )
                self.assertEqual(result["question_type"], expected_type)
                self.assertEqual(result["source"], "gemini")
                response_schema = client.models.generate_content.call_args.kwargs[
                    "config"
                ].response_schema
                self.assertEqual(
                    response_schema["properties"]["question_type"]["enum"],
                    [expected_type],
                )

    def test_wrong_type_is_retried_and_valid_response_is_used(self):
        wrong_type = GeneratedQuestion(
            question_type="conceptual",
            prompt="Explain a Python concept.",
            notes=["Explain the concept.", "Give an example.", "Discuss tradeoffs."],
        )
        correct_type = GeneratedQuestion(
            question_type="coding",
            prompt="Write a function that returns the largest value in a list.",
            notes=["Handle an empty list.", "Compare values.", "Explain complexity."],
            sample_input="[2, 5, 1]",
            expected_output="5",
            constraints=["The list may contain negative integers."],
        )
        generate_content = unittest.mock.Mock(
            side_effect=[
                SimpleNamespace(parsed=wrong_type),
                SimpleNamespace(parsed=correct_type),
            ]
        )
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )

        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_interview_question("python", "beginner", 2)

        self.assertEqual(generate_content.call_count, 2)
        self.assertEqual(result["question_type"], "coding")
        self.assertEqual(result["source"], "gemini")

    def test_repeated_wrong_type_uses_matching_builtin_fallback(self):
        wrong_type = GeneratedQuestion(
            question_type="conceptual",
            prompt="Explain a Python concept.",
            notes=["Explain the concept.", "Give an example.", "Discuss tradeoffs."],
        )
        generate_content = unittest.mock.Mock(
            return_value=SimpleNamespace(parsed=wrong_type)
        )
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )

        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_interview_question("python", "beginner", 2)

        self.assertEqual(generate_content.call_count, 2)
        self.assertEqual(result["question_type"], "coding")
        self.assertEqual(result["source"], "fallback")
        self.assertTrue(result["sample_input"])
        self.assertTrue(result["expected_output"])
        self.assertTrue(result["constraints"])

    def test_unexpected_format_falls_back_after_one_retry(self):
        generate_content = unittest.mock.Mock(
            side_effect=[
                SimpleNamespace(text="not JSON"),
                SimpleNamespace(text="still not JSON"),
            ]
        )
        client = SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content)
        )

        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_interview_question("python", "beginner", 2)

        self.assertEqual(generate_content.call_count, 2)
        self.assertEqual(result["question_type"], "coding")
        self.assertEqual(result["source"], "fallback")

    def test_normalizes_unambiguous_question_type_alias(self):
        generated = {
            "question_type": " Problem Solving ",
            "prompt": "Describe how you would clean an inconsistent data set.",
            "notes": ["Clarify requirements.", "Plan the process.", "Validate results."],
        }
        client = SimpleNamespace(
            models=SimpleNamespace(
                generate_content=unittest.mock.Mock(
                    return_value=SimpleNamespace(parsed=generated)
                )
            )
        )

        with patch("interviewiq.gemini.get_api_key", return_value="test-key"), patch(
            "interviewiq.gemini._create_client", return_value=client
        ):
            result = generate_interview_question("python", "beginner", 4)

        self.assertEqual(result["question_type"], "problem-solving")
        self.assertEqual(result["source"], "gemini")

    def test_domain_specific_and_custom_role_generation_modes(self):
        finance_questions = get_questions("finance_accounting", "intermediate")
        self.assertIn("numerical", [item["question_type"] for item in finance_questions])
        self.assertNotIn("coding", [item["question_type"] for item in finance_questions])

        engineering_questions = get_questions("thermodynamics", "beginner")
        self.assertIn("numerical", [item["question_type"] for item in engineering_questions])
        self.assertNotIn("coding", [item["question_type"] for item in engineering_questions])

        custom_programming = get_questions(
            "custom_role", "advanced", "Frontend Developer", "auto"
        )
        self.assertIn("coding", [item["question_type"] for item in custom_programming])
        self.assertTrue(next(
            item for item in custom_programming if item["question_type"] == "coding"
        )["sample_input"])

        custom_professional = get_questions(
            "custom_role", "advanced", "Product Manager", "auto"
        )
        self.assertNotIn("coding", [item["question_type"] for item in custom_professional])

    def test_supported_interview_lengths_produce_complete_rounds(self):
        for question_count in INTERVIEW_LENGTHS:
            with self.subTest(question_count=question_count):
                questions = get_questions(
                    "python", "beginner", question_count=question_count
                )
                self.assertEqual(len(questions), question_count)
                self.assertEqual(
                    [item["id"] for item in questions],
                    [
                        f"python-beginner-{number}"
                        for number in range(1, question_count + 1)
                    ],
                )
                self.assertEqual(
                    len({item["prompt"] for item in questions}), question_count
                )
                for category_info in SPECIALIZATIONS:
                    role_questions = get_questions(
                        category_info.id,
                        "beginner",
                        "Practice Role" if category_info.id == "custom_role" else "",
                        "professional",
                        question_count,
                    )
                    self.assertEqual(len(role_questions), question_count)
                    self.assertEqual(
                        len({item["prompt"] for item in role_questions}),
                        question_count,
                    )
                    for question in role_questions:
                        if question["question_type"] == "coding":
                            self.assertTrue(question["sample_input"])
                            self.assertTrue(question["expected_output"])
                            self.assertTrue(question["constraints"])
        with self.assertRaises(ValueError):
            get_questions("python", "beginner", question_count=7)

    def test_custom_role_prompt_uses_selected_role_and_question_style(self):
        _, prompt = _build_prompts(
            "custom_role",
            "advanced",
            2,
            (),
            role_name="Frontend Developer",
            role_style="auto",
        )
        self.assertIn("Selected specialization or role: Frontend Developer", prompt)
        self.assertIn("Interview approach: programming", prompt)
        self.assertIn("Required question type: coding", prompt)
        self.assertIn("Only use coding when the selected role is programming-focused", prompt)

    def test_similar_questions_are_rejected(self):
        self.assertTrue(
            _is_similar_to_previous(
                "What is overfitting in machine learning?",
                ["What is overfitting in machine learning?"],
            )
        )
        self.assertFalse(
            _is_similar_to_previous(
                "How would you monitor a deployed model?",
                ["What is overfitting in machine learning?"],
            )
        )


if __name__ == "__main__":
    unittest.main()
