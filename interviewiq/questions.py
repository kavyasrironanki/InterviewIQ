"""Curated practice questions. No network calls."""

from interviewiq.config import (
    INTERVIEW_LENGTHS,
    QUESTIONS_PER_ROUND,
    get_category,
    get_role_mode,
)

_PROGRAMMING_TYPE_SEQUENCE = (
    "conceptual",
    "coding",
    "scenario",
    "problem-solving",
    "conceptual",
)
_HR_TYPE_SEQUENCE = ("behavioral", "situational", "behavioral", "situational", "behavioral")
_TECHNICAL_TYPE_SEQUENCE = (
    "technical",
    "scenario",
    "problem-solving",
    "numerical",
    "conceptual",
)
_ANALYTICAL_TYPE_SEQUENCE = (
    "technical",
    "numerical",
    "problem-solving",
    "scenario",
    "conceptual",
)
_FINANCE_TYPE_SEQUENCE = (
    "technical",
    "numerical",
    "scenario",
    "problem-solving",
    "numerical",
)
_PROFESSIONAL_TYPE_SEQUENCE = (
    "behavioral",
    "situational",
    "scenario",
    "behavioral",
    "situational",
)


def get_question_type(
    category: str,
    number: int,
    role_name: str = "",
    role_style: str = "auto",
) -> str:
    """Return a role-appropriate question type for this round position."""
    mode = get_role_mode(category, role_name, role_style)
    if category == "hr":
        sequence = _HR_TYPE_SEQUENCE
    elif mode == "programming":
        sequence = _PROGRAMMING_TYPE_SEQUENCE
    elif mode in ("finance",):
        sequence = _FINANCE_TYPE_SEQUENCE
    elif mode == "analytical":
        sequence = _ANALYTICAL_TYPE_SEQUENCE
    elif mode == "professional":
        sequence = _PROFESSIONAL_TYPE_SEQUENCE
    else:
        sequence = _TECHNICAL_TYPE_SEQUENCE
    return sequence[(number - 1) % len(sequence)]


def _topic_for_number(category: str, number: int) -> str:
    topics = get_category(category).topics
    round_index, position = divmod(number - 1, QUESTIONS_PER_ROUND)
    return topics[(position + round_index) % len(topics)]


# Each item is (prompt, talking points).
_BANK: dict[str, dict[str, list[tuple[str, list[str]]]]] = {
    "python": {
        "beginner": [
            (
                "What is the difference between a list and a tuple?",
                [
                    "A list is mutable, so items can be added, removed, or replaced.",
                    "A tuple is immutable after it is created.",
                    "Lists fit collections that change. Tuples fit fixed records, such as a coordinate.",
                ],
            ),
            (
                "What does a Python function return if it has no return statement?",
                [
                    "It returns None.",
                    "The function still runs its body.",
                    "None is a real object, not an error by itself.",
                ],
            ),
            (
                "How is a dictionary different from a list?",
                [
                    "A list stores items in order and is accessed by index.",
                    "A dictionary stores key-value pairs and is accessed by key.",
                    "Use a dictionary when the label matters more than the position.",
                ],
            ),
            (
                "What is the difference between == and is?",
                [
                    "== checks whether values are equal.",
                    "is checks whether two names point to the same object.",
                    "Equal values can still be different objects.",
                ],
            ),
            (
                "What is a for loop good for, and what is range used for?",
                [
                    "A for loop walks through each item in a sequence.",
                    "range(n) produces the numbers 0 through n-1.",
                    "You can loop over a list directly without using an index.",
                ],
            ),
        ],
        "intermediate": [
            (
                "What problem does a list comprehension solve? Give a small example in words.",
                [
                    "It builds a new list from an existing sequence in one expression.",
                    "A typical form is: new list equals an expression for each item, with an optional filter.",
                    "It is readable for simple transforms and harder to read when the logic gets long.",
                ],
            ),
            (
                "What are *args and **kwargs used for?",
                [
                    "*args collects extra positional arguments into a tuple.",
                    "**kwargs collects extra keyword arguments into a dictionary.",
                    "They help when a function must accept a flexible number of inputs.",
                ],
            ),
            (
                "How do try, except, else, and finally work together?",
                [
                    "try holds the code that might fail.",
                    "except runs when a matching exception is raised.",
                    "else runs only if no exception occurred. finally runs either way, which suits cleanup.",
                ],
            ),
            (
                "What is the difference between a shallow copy and a deep copy?",
                [
                    "A shallow copy makes a new outer container but reuses the inner objects.",
                    "A deep copy duplicates nested objects as well.",
                    "Changing a nested list can still affect the other side after a shallow copy.",
                ],
            ),
            (
                "How should you organize reusable code into modules?",
                [
                    "A module is a .py file. Related modules can live in a package folder with __init__.py.",
                    "Import only what a file needs, using clear names.",
                    "Keep side effects out of import time when you can.",
                ],
            ),
        ],
        "advanced": [
            (
                "What is the GIL, and when does it matter?",
                [
                    "CPython's global interpreter lock lets only one thread run Python bytecode at a time.",
                    "It limits CPU-bound multithreading. Threads can still help with waiting on I/O.",
                    "CPU-bound parallelism often uses processes or native extensions that release the GIL.",
                ],
            ),
            (
                "Explain a decorator without writing a long code sample.",
                [
                    "A decorator is a function that wraps another function and returns a new callable.",
                    "The wrapper can run code before and after the original function.",
                    "functools.wraps keeps the original name and docstring.",
                ],
            ),
            (
                "Why can a generator use less memory than building a full list?",
                [
                    "A generator yields one value at a time and pauses.",
                    "It does not store the whole sequence unless the caller collects it.",
                    "That helps when the sequence is large or infinite in theory.",
                ],
            ),
            (
                "What is method resolution order in multiple inheritance?",
                [
                    "MRO is the order Python searches classes for a method.",
                    "CPython uses the C3 linearization so the order stays consistent.",
                    "super() follows that order. It is not simply 'the parent class'.",
                ],
            ),
            (
                "A function is slow. How would you find out why before rewriting it?",
                [
                    "Measure first with a profiler such as cProfile, rather than guessing.",
                    "Look for the functions that consume the most time, including library calls.",
                    "Check whether the cost is CPU, memory, or waiting on I/O, then optimize that part.",
                ],
            ),
        ],
    },
    "ai_ml": {
        "beginner": [
            (
                "What is the difference between supervised and unsupervised learning?",
                [
                    "Supervised learning trains on examples that already have labels.",
                    "Unsupervised learning looks for structure when labels are absent.",
                    "Predicting house prices is supervised. Grouping customers by behavior is often unsupervised.",
                ],
            ),
            (
                "In a dataset, what is a feature and what is a label?",
                [
                    "A feature is an input the model can use, such as age or square footage.",
                    "A label is the outcome you want to predict in supervised learning.",
                    "Rows are examples. Columns are usually features, plus a label column when you have one.",
                ],
            ),
            (
                "What is overfitting, in plain language?",
                [
                    "The model memorizes the training examples instead of learning a pattern that generalizes.",
                    "Training score looks excellent, but new data performs worse.",
                    "More data, simpler models, and a held-out test set help you notice it.",
                ],
            ),
            (
                "Why do we split data into training and test sets?",
                [
                    "The model learns from the training set.",
                    "The test set estimates how it behaves on unseen examples.",
                    "If you tune the model on the test set, the score stops being an honest check.",
                ],
            ),
            (
                "Name a classification problem and a regression problem.",
                [
                    "Classification predicts a category, such as spam or not spam.",
                    "Regression predicts a number, such as temperature or price.",
                    "The metrics differ: accuracy-style scores for classes, error size for numbers.",
                ],
            ),
        ],
        "intermediate": [
            (
                "When is recall more important than precision?",
                [
                    "Precision asks how many predicted positives were truly positive.",
                    "Recall asks how many actual positives the model found.",
                    "Recall matters more when missing a positive case is costly, such as a disease screen.",
                ],
            ),
            (
                "What is gradient descent trying to do?",
                [
                    "It adjusts model parameters to reduce a loss function.",
                    "Each step moves a little in the direction that lowers the loss.",
                    "The learning rate controls the step size. Too large can diverge. Too small is slow.",
                ],
            ),
            (
                "What is the bias-variance tradeoff?",
                [
                    "High bias means the model is too simple and misses the pattern.",
                    "High variance means the model is too sensitive to the particular training sample.",
                    "The useful model sits where both errors are acceptable on new data.",
                ],
            ),
            (
                "What does cross-validation give you that a single split might not?",
                [
                    "It rotates which slice of data is held out.",
                    "You see whether the score was lucky because of one split.",
                    "It uses more of the data for both training and evaluation over the folds.",
                ],
            ),
            (
                "What is data leakage?",
                [
                    "Information from the test set, or from the future, sneaks into training.",
                    "The model looks accurate and then fails in real use.",
                    "Fit preprocessing on training data only, and keep target-derived columns out of the features.",
                ],
            ),
        ],
        "advanced": [
            (
                "Explain backpropagation at a high level.",
                [
                    "A forward pass makes a prediction and computes the loss.",
                    "Backpropagation applies the chain rule to find how each weight affected that loss.",
                    "Those gradients feed an optimizer such as gradient descent or Adam.",
                ],
            ),
            (
                "What problem do vanishing gradients cause, and what is one mitigation?",
                [
                    "Early layers receive tiny updates, so deep networks stop learning useful features.",
                    "It showed up often with sigmoid activations in deep stacks.",
                    "ReLU, residual connections, and careful initialization are common mitigations.",
                ],
            ),
            (
                "How do bagging and boosting differ?",
                [
                    "Bagging trains models independently on bootstrap samples and averages them. Random forests do this.",
                    "Boosting trains models in sequence, each one focusing more on earlier mistakes.",
                    "Bagging mainly reduces variance. Boosting can reduce bias but can also overfit if it is pushed too far.",
                ],
            ),
            (
                "When might a transformer be a better fit than a CNN?",
                [
                    "Transformers handle sequences and long-range relationships with attention.",
                    "CNNs are a strong default for local spatial patterns in images.",
                    "The choice also depends on data size, compute, and whether a pretrained model exists.",
                ],
            ),
            (
                "How would you choose a metric before you train?",
                [
                    "Start from the decision the model supports and the cost of each kind of error.",
                    "Class balance matters: accuracy can hide failure on a rare class.",
                    "Pick the metric first, then compare models against that metric on held-out data.",
                ],
            ),
        ],
    },
    "hr": {
        "beginner": [
            (
                "Tell me about yourself.",
                [
                    "Use a short present-past-future shape: what you do now, a relevant highlight, and what you want next.",
                    "Keep it under a minute and tied to the role.",
                    "Skip your full biography. Choose two facts that help the interviewer ask a follow-up.",
                ],
            ),
            (
                "Why do you want this role?",
                [
                    "Name something specific about the work, not only the company brand.",
                    "Connect it to a skill you already have or are building.",
                    "Show that you understand what the job involves day to day.",
                ],
            ),
            (
                "What is one of your strengths?",
                [
                    "Pick a strength the role actually uses.",
                    "Add a small example so it is not only a label.",
                    "Stay concrete: what you did, and what changed because of it.",
                ],
            ),
            (
                "Tell me about a mistake you made and what you did next.",
                [
                    "Choose a real mistake with a modest scope.",
                    "Explain what you did to fix it and what you changed afterward.",
                    "Avoid blaming other people or choosing a story that is still unresolved.",
                ],
            ),
            (
                "Where do you see yourself in two years?",
                [
                    "Talk about skills and responsibility, not only a job title.",
                    "Show you can grow in this kind of role.",
                    "Keep it believable for the level you are applying to.",
                ],
            ),
        ],
        "intermediate": [
            (
                "Tell me about a time you disagreed with a teammate.",
                [
                    "Set the scene in one or two sentences.",
                    "Explain how you listened, what you said, and how you decided.",
                    "End with the result and what you would repeat. Use the STAR shape: situation, task, action, result.",
                ],
            ),
            (
                "Describe a project you are proud of. What was your role?",
                [
                    "Say what the project was for and what you personally owned.",
                    "Separate your work from the team's work.",
                    "Include a result: a metric, a user outcome, or a lesson if you have no number.",
                ],
            ),
            (
                "How do you prioritize when several tasks feel urgent?",
                [
                    "Mention how you clarify deadlines, impact, and dependencies.",
                    "Give one example of saying what would wait, and why.",
                    "Show that you communicate the plan instead of disappearing into the work.",
                ],
            ),
            (
                "Tell me about a time you received critical feedback.",
                [
                    "State the feedback plainly, without defending yourself first.",
                    "Describe what you changed in your work.",
                    "A strong ending is the later result, even if it was small.",
                ],
            ),
            (
                "Why are you looking for a new role or a new opportunity?",
                [
                    "Keep the reason forward-looking: learning, scope, or the kind of problems you want.",
                    "Avoid a long complaint about a past team or manager.",
                    "Connect the reason to this specific opportunity.",
                ],
            ),
        ],
        "advanced": [
            (
                "Describe a time you influenced a decision without being the person in charge.",
                [
                    "Show how you understood the other person's goal.",
                    "Explain the evidence or prototype you brought, not only your opinion.",
                    "Be honest about whether you won the decision or improved it.",
                ],
            ),
            (
                "Tell me about a failure that changed how you work.",
                [
                    "Own your part of the failure in the first few sentences.",
                    "Describe the new habit or check you added.",
                    "Pick a story where the change is still visible in how you work now.",
                ],
            ),
            (
                "How would you handle a teammate you depend on who is missing deadlines?",
                [
                    "Start with a private, specific conversation and assume there may be a blocker.",
                    "Agree on the next deliverable and how you will check in.",
                    "If it continues, involve the right lead with facts, not a character judgment.",
                ],
            ),
            (
                "How would you onboard yourself onto a team whose goals are unclear?",
                [
                    "Talk to the people closest to the work and write down what you heard.",
                    "Ask what 'good' looks like for the next few weeks.",
                    "Share a short plan early so others can correct it.",
                ],
            ),
            (
                "Describe a tradeoff you made between speed and quality. How did you decide?",
                [
                    "Name the constraint: a date, a user impact, or a risk.",
                    "Say what you shipped, what you deliberately left out, and what you tracked afterward.",
                    "Show judgment. Faster is not always better, and polish is not always the goal.",
                ],
            ),
        ],
    },
}


def _coding_fallback(
    category: str, difficulty: str, role_name: str = "", number: int = 1
) -> dict:
    """Return a self-contained built-in coding task for an offline round."""
    if category == "python":
        if difficulty == "beginner":
            prompt = "Write a function `count_words(text)` that returns the number of whitespace-separated words in a string."
            sample_input, expected_output = '"hello hello world"', "3"
            constraints = ["text contains at most 10,000 characters."]
            notes = ["Split on whitespace so repeated spaces do not create empty words.", "Handle an empty or whitespace-only string.", "Return an integer and consider the input's time complexity."]
        elif difficulty == "intermediate":
            prompt = "Write a function `group_anagrams(words)` that groups words containing the same letters. The order of groups does not matter."
            sample_input, expected_output = '["eat", "tea", "tan", "ate", "nat", "bat"]', '[["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]'
            constraints = ["1 <= len(words) <= 10,000.", "Words contain lowercase English letters."]
            notes = ["Use a canonical signature such as sorted letters as a dictionary key.", "Append each word to its matching group.", "Aim for linear grouping apart from building each key."]
        else:
            prompt = "Write a function `merge_intervals(intervals)` that merges all overlapping intervals and returns the result sorted by start."
            sample_input, expected_output = "[[1, 3], [2, 6], [8, 10], [15, 18]]", "[[1, 6], [8, 10], [15, 18]]"
            constraints = ["0 <= len(intervals) <= 100,000.", "Each interval is [start, end] with start <= end."]
            notes = ["Sort intervals by their start value.", "Extend the last output interval when the next one overlaps.", "State the time and space complexity."]
    elif category == "ai_ml":
        if difficulty == "beginner":
            prompt = "Write `accuracy_score(actual, predicted)` to return the fraction of predictions that exactly match the labels."
            sample_input, expected_output = "actual=[1, 0, 1, 1], predicted=[1, 1, 1, 0]", "0.5"
            constraints = ["The two lists have equal length.", "Assume at least one example."]
            notes = ["Count matching label pairs.", "Divide by the number of examples.", "Mention that accuracy can be misleading on imbalanced data."]
        elif difficulty == "intermediate":
            prompt = "Write `precision_recall(actual, predicted)` for binary labels, returning both precision and recall for the positive label 1."
            sample_input, expected_output = "actual=[1, 0, 1, 1], predicted=[1, 1, 1, 0]", '{"precision": 0.6667, "recall": 0.6667}'
            constraints = ["The two lists have equal, nonzero length.", "If a denominator is zero, return 0 for that metric."]
            notes = ["Count true positives, false positives, and false negatives.", "Precision divides true positives by predicted positives.", "Recall divides true positives by actual positives."]
        else:
            prompt = "Write `binary_cross_entropy(labels, probabilities)` to compute the mean binary cross-entropy loss."
            sample_input, expected_output = "labels=[1, 0], probabilities=[0.9, 0.2]", "0.164 (rounded to 3 decimals)"
            constraints = ["The lists have equal, nonzero length.", "Probabilities are between 0 and 1; clamp them away from exact 0 and 1 for numerical safety."]
            notes = ["Use -[y*log(p) + (1-y)*log(1-p)] for each example.", "Average the per-example losses.", "Protect logarithms from exact zero probabilities."]
    else:
        role = role_name or get_category(category).name
        language = {
            "python": "Python",
            "java": "Java",
            "cpp": "C++",
            "web_development": "JavaScript",
            "ai_ml": "Python",
            "data_science": "Python",
            "deep_learning": "Python",
            "dsa": "the language of your choice",
        }.get(category, "the language used for this role")
        if category == "dsa" and difficulty != "beginner":
            prompt = (
                f"Using {language}, write a function that returns the indices of two "
                "values in an integer array whose sum equals a target. Return an empty "
                "result if no pair exists."
            )
            sample_input, expected_output = "values=[2, 7, 11, 15], target=9", "[0, 1]"
            constraints = ["Do not reuse the same array element.", "Explain the time and space complexity."]
            notes = ["Use a lookup structure to avoid checking every pair.", "Handle duplicate values and no-solution input.", "Explain the complexity trade-off."]
        elif difficulty == "beginner":
            prompt = (
                f"Using {language}, write a function for a {role} task that counts "
                "how many numeric readings in a list are at or above a given threshold."
            )
            sample_input, expected_output = "readings=[2, 5, 8, 3], threshold=5", "2"
            constraints = ["The list may be empty.", "Readings and threshold are numbers."]
            notes = ["Inspect each reading once.", "Include values equal to the threshold.", "Return zero for an empty list."]
        elif difficulty == "intermediate":
            prompt = (
                f"Using {language}, write a function for a {role} task that groups "
                "records by a string key and returns each group with its item count."
            )
            sample_input, expected_output = '[{"type":"A"},{"type":"B"},{"type":"A"}]', '{"A":2,"B":1}'
            constraints = ["The key may be missing from a record.", "Define how malformed records are handled."]
            notes = ["Choose an appropriate map or dictionary.", "Handle missing keys consistently.", "State time and space complexity."]
        else:
            prompt = (
                f"Using {language}, design and implement a {role} function that merges "
                "overlapping numeric ranges and returns the ranges in sorted order."
            )
            sample_input, expected_output = "[[1, 3], [2, 6], [8, 10]]", "[[1, 6], [8, 10]]"
            constraints = ["The input may be empty or unsorted.", "Each range has a start no greater than its end."]
            notes = ["Sort by each range's start.", "Merge adjacent overlaps carefully.", "Analyze time and auxiliary space."]

    if number > QUESTIONS_PER_ROUND:
        round_index = (number - 1) // QUESTIONS_PER_ROUND
        role = role_name or get_category(category).name
        language = {
            "python": "Python",
            "java": "Java",
            "cpp": "C++",
            "web_development": "JavaScript",
            "ai_ml": "Python",
            "data_science": "Python",
            "deep_learning": "Python",
            "dsa": "the language of your choice",
        }.get(category, "the language used for this role")
        if category == "python":
            alternatives = (
                (
                    "Write `first_duplicate(values)` to return the first value encountered a second time, or None if all values are unique.",
                    "[4, 2, 7, 2, 9]",
                    "2",
                    ["The list can be empty.", "Return the first repeated value in iteration order."],
                    ["Track previously seen values.", "Do not sort if that would change encounter order.", "State time and space complexity."],
                ),
                (
                    "Write `rotate_right(values, steps)` to rotate a list to the right by the given number of steps.",
                    "values=[1, 2, 3, 4], steps=1",
                    "[4, 1, 2, 3]",
                    ["The list can be empty.", "steps can be larger than the list length."],
                    ["Reduce steps modulo the list length.", "Handle empty input before taking a modulo.", "Explain the time and space complexity."],
                ),
            )
        elif category in ("ai_ml", "data_science", "deep_learning"):
            alternatives = (
                (
                    "Implement `confusion_counts(actual, predicted)` for binary labels and return true positives, false positives, true negatives, and false negatives.",
                    "actual=[1, 0, 1, 0], predicted=[1, 1, 0, 0]",
                    '{"tp": 1, "fp": 1, "tn": 1, "fn": 1}',
                    ["Both input lists have equal length.", "Labels are 0 or 1."],
                    ["Compare each actual and predicted label once.", "Keep all four cases distinct.", "Mention how empty input should be handled."],
                ),
                (
                    "Implement `mean_squared_error(actual, predicted)` to calculate the average squared difference between numeric labels and predictions.",
                    "actual=[2, 4, 6], predicted=[1, 5, 5]",
                    "1.333 (rounded to 3 decimals)",
                    ["The input lists have equal, nonzero length.", "Inputs contain finite numeric values."],
                    ["Square each residual before averaging.", "Do not confuse MSE with root mean squared error.", "Consider numerical precision and input validation."],
                ),
            )
        else:
            alternatives = (
                (
                    f"Using {language}, write a function for a {role} task that returns the first pair of distinct array indices whose values sum to a target, or an empty result if no pair exists.",
                    "values=[3, 8, 4, 6], target=10",
                    "[0, 2]",
                    ["Do not reuse an array element.", "The input may contain duplicate values."],
                    ["Use a lookup structure for previously seen values.", "Return indices in a clearly defined order.", "Explain time and space complexity."],
                ),
                (
                    f"Using {language}, write a function for a {role} task that removes repeated values from a list while preserving the original order.",
                    "[5, 2, 5, 1, 2]",
                    "[5, 2, 1]",
                    ["The list may be empty.", "Preserve the first occurrence of each value."],
                    ["Track values already emitted.", "Do not reorder the result.", "State time and additional-space complexity."],
                ),
            )
        prompt, sample_input, expected_output, constraints, notes = alternatives[
            (round_index - 1) % len(alternatives)
        ]

    return {
        "prompt": prompt,
        "notes": notes,
        "question_type": "coding",
        "sample_input": sample_input,
        "expected_output": expected_output,
        "constraints": constraints,
        "source": "fallback",
    }


def _scenario_fallback(
    category: str,
    difficulty: str,
    question_type: str,
    number: int,
    role_name: str = "",
    role_style: str = "auto",
) -> dict:
    category_info = get_category(category)
    role = role_name or category_info.name
    if number > QUESTIONS_PER_ROUND and question_type in (
        "behavioral",
        "situational",
    ):
        occurrence = sum(
            get_question_type(category, prior, role_name, role_style)
            == question_type
            for prior in range(1, number + 1)
        ) - 1
        if category == "hr" and question_type == "behavioral":
            prompts = (
                "Tell me about a time you had to prioritize competing requests from different people.",
                "Describe a time you helped someone feel included or supported at work.",
                "Tell me about a mistake you made in a people-related process and how you addressed it.",
                "Describe a time you protected confidential information while helping a stakeholder.",
                "Tell me about a time you improved a hiring or onboarding experience.",
                "Describe a time you had to deliver an unpopular but necessary message with empathy.",
                "Tell me about a time you resolved a sensitive employee concern fairly.",
                "Describe how you rebuilt trust after a communication issue.",
                "Tell me about a time you used feedback to improve a people process.",
            )
        elif category == "hr":
            prompts = (
                "A hiring manager and a candidate disagree about interview feedback. How would you review the evidence and ensure the next step is fair and respectful?",
                "Several urgent employee requests arrive at once, but your team has limited capacity. How would you prioritize and communicate the plan?",
                "You notice a potential confidentiality issue in a recruitment process. What immediate steps would you take and who would you involve?",
                "A new employee reports that the role differs from what they expected. How would you investigate and work toward a constructive resolution?",
                "A team member raises a concern about unfair treatment. How would you listen, document the concern, and decide what to do next?",
                "A candidate requests an accommodation late in the interview process. How would you respond and coordinate a consistent, accessible experience?",
            )
        elif question_type == "behavioral":
            prompts = (
                f"Tell me about a time you had to prioritize competing goals in your {role}. How did you decide what came first?",
                f"Describe a time you helped a colleague succeed in a {role} project.",
                f"Tell me about a setback in your {role} work and how you recovered.",
                f"Describe a time you changed your approach after receiving feedback as a {role}.",
                f"Tell me about a time you identified a risk early in a {role} project.",
                f"Describe a time you used evidence to influence a decision as a {role}.",
                f"Tell me about a time you balanced quality and speed in your {role}.",
                f"Describe a difficult stakeholder conversation you handled as a {role}.",
                f"Tell me about a time you made a difficult but fair decision in your {role}.",
            )
        else:
            prompts = (
                f"A quality issue appears late in a {role} project. How would you assess risk and decide whether to pause or proceed?",
                f"Two stakeholders ask you to prioritize conflicting work as a {role}. How would you reach an informed decision?",
                f"A resource you depend on becomes unavailable just before a deadline. How would you respond in your {role}?",
                f"An end user is affected by an unexpected issue in your {role} work. What would you do first and how would you keep them informed?",
                f"You discover an assumption behind your {role} plan is incorrect. How would you adjust the plan and communicate the impact?",
                f"A teammate proposes a shortcut that may create risk in your {role} work. How would you handle the discussion?",
            )
        prompt = prompts[occurrence % len(prompts)]
        notes = [
            "Clarify the facts, constraints, and people affected.",
            "Choose a practical and fair response, then communicate it clearly.",
            "State the outcome you would measure and how you would follow up.",
        ]
        if difficulty == "advanced":
            prompt += " Explain the trade-offs and how you would evaluate the outcome."
        return {
            "prompt": prompt,
            "notes": notes,
            "question_type": question_type,
            "sample_input": "",
            "expected_output": "",
            "constraints": [],
            "source": "fallback",
        }
    if category == "hr":
        if question_type == "situational":
            if number == 2:
                prompt = "You are assigned a task with an unclear deadline and limited guidance. How would you clarify expectations, plan your work, and keep your manager informed?"
                notes = ["Ask focused questions about priority, scope, and the expected result.", "Propose a plan and identify risks early.", "Share progress and raise blockers before they threaten delivery."]
            else:
                prompt = "A candidate has accepted an offer but raises a concern about the role just before their start date. How would you understand the concern, coordinate a fair response, and keep communication clear?"
                notes = ["Ask questions and listen before defending your approach.", "Compare options against the deadline and shared goals.", "Agree on next steps and communicate the decision."]
        else:
            prompts = {
                1: "Tell me about a time you had to adapt your communication style to work effectively with someone.",
                3: "Tell me about a time you received difficult feedback. How did you respond, and what changed afterward?",
                5: "Describe a time you helped resolve a disagreement between colleagues while keeping the discussion respectful.",
            }
            prompt = prompts.get(number, prompts[1])
            notes = ["Give enough context to explain the situation.", "Describe the specific change or action you took and why.", "Share the outcome and what you learned."]
    elif (
        category == "python"
        and question_type == "scenario"
        and number <= QUESTIONS_PER_ROUND
    ):
        prompt = "A Python script that used to finish quickly is now slow on a much larger input. How would you investigate and improve it?"
        notes = ["Measure and profile before changing code.", "Check algorithmic complexity and avoid repeated expensive work.", "Retest correctness and compare performance on representative inputs."]
    elif (
        category == "ai_ml"
        and question_type == "scenario"
        and number <= QUESTIONS_PER_ROUND
    ):
        prompt = "A model performs well in testing but its predictions become less reliable after deployment. What would you investigate first?"
        notes = ["Check for changes in input data and label distributions.", "Review data quality, leakage, and training-serving consistency.", "Define monitoring and a safe retraining or rollback plan."]
    elif (
        category == "python"
        and question_type == "problem-solving"
        and number <= QUESTIONS_PER_ROUND
    ):
        prompt = "You receive a list of records with duplicate IDs and some missing values. Describe a step-by-step approach to produce a clean result while preserving valid records."
        notes = ["Clarify how duplicates and missing values should be treated.", "Choose data structures that make the cleanup efficient.", "Validate the output and explain the time complexity."]
    elif question_type == "behavioral":
        prompt_by_number = {
            1: f"Tell me about a time you made a decision with incomplete information in a {role} context. What did you consider, and what happened?",
            4: f"Describe a time you improved a process or outcome as a {role}. How did you measure whether your change worked?",
        }
        prompt = (
            prompt_by_number.get(
                number,
                f"Tell me about a time you worked with others to achieve a goal as a {role}. What did you contribute, and what was the outcome?",
            )
        )
        notes = [
            "Give a concise context and clarify your responsibility.",
            "Explain your decision and the reasoning behind it.",
            "Share the result and one lesson you applied afterward.",
        ]
    elif question_type == "situational":
        prompt = (
            f"You are working as a {role} and an important deliverable is at risk "
            "because of an unexpected blocker. How would you assess the impact, "
            "coordinate with the right people, and agree on a safe next step?"
            if number == 2
            else f"As a {role}, you discover that a stakeholder's priorities have changed after work has started. How would you clarify the new goal, adjust the plan, and communicate trade-offs?"
        )
        notes = [
            "Clarify the impact, urgency, and any safety or quality constraints.",
            "Communicate early and coordinate practical options.",
            "Confirm ownership, next steps, and follow-up checks.",
        ]
    elif question_type == "scenario":
        topic = _topic_for_number(category, number)
        prompt = (
            f"A {role} project encounters an unexpected issue involving {topic}. "
            "How would you investigate the cause, reduce immediate risk, and prevent "
            "the issue from recurring?"
        )
        notes = [
            f"Establish the facts and relevant constraints around {topic}.",
            "Choose a safe, evidence-based response and communicate its impact.",
            "Validate the result and identify a prevention or monitoring step.",
        ]
    elif question_type == "problem-solving":
        topic = _topic_for_number(category, number)
        prompt = (
            f"You need to improve a real {role} process related to {topic}, but have "
            "limited time and incomplete information. How would you define the problem, "
            "compare options, and validate your solution?"
        )
        notes = [
            "Define the desired outcome and gather the most important evidence.",
            "Compare feasible options against constraints, risk, and impact.",
            "Set a measurable validation step and explain trade-offs.",
        ]
    else:
        topic = _topic_for_number(category, number)
        prompt = (
            f"A {role} project has to resolve a practical challenge involving {topic}. "
            "Describe a structured approach, the information you would need, and how "
            "you would check that the result is reliable."
        )
        notes = [
            f"Connect the response to the relevant principles of {topic}.",
            "State assumptions and relevant quality, safety, or business constraints.",
            "Explain how you would verify the outcome and communicate it.",
        ]

    if difficulty == "advanced":
        prompt += " Explain the tradeoffs in your approach and how you would validate it."
    return {
        "prompt": prompt,
        "notes": notes,
        "question_type": question_type,
        "sample_input": "",
        "expected_output": "",
        "constraints": [],
        "source": "fallback",
    }


def _numerical_fallback(
    category: str,
    difficulty: str,
    number: int,
    role_name: str = "",
    role_style: str = "auto",
) -> dict:
    """Create a short applied calculation without implying it is a coding task."""
    category_info = get_category(category)
    role = role_name or category_info.name
    if number > QUESTIONS_PER_ROUND:
        occurrence = sum(
            get_question_type(category, prior, role_name, role_style) == "numerical"
            for prior in range(1, number + 1)
        ) - 1
        initial_occurrences = sum(
            get_question_type(category, prior, role_name, role_style) == "numerical"
            for prior in range(1, QUESTIONS_PER_ROUND + 1)
        )
        variant_index = occurrence - initial_occurrences
        if category == "finance_accounting":
            tasks = (
                (
                    "A service costs $50 per unit to deliver and sells for $80 per unit. Fixed costs are $36,000. Calculate the break-even number of units.",
                    ["Break-even units equal fixed costs divided by contribution per unit.", "Contribution per unit is selling price minus variable cost.", "State how rounding affects the required whole units."],
                ),
                (
                    "A department budgeted $48,000 for a cost but spent $52,800. Calculate the amount and percentage variance, and state whether it is favorable or unfavorable.",
                    ["Calculate actual minus budgeted cost.", "Divide the difference by the budget to find the percentage.", "Explain the sign using the perspective of a cost."],
                ),
                (
                    "A company has total debt of $210,000 and shareholders' equity of $140,000. Calculate its debt-to-equity ratio and explain one limitation.",
                    ["Divide total debt by shareholders' equity.", "Show the ratio clearly.", "Mention that industry context affects interpretation."],
                ),
                (
                    "A business begins the month with $18,000 cash, receives $27,500, and pays $31,200. Calculate its ending cash balance and name one item that could make cash flow differ from profit.",
                    ["Add cash receipts and subtract cash payments from opening cash.", "Keep the answer in dollars.", "Distinguish cash timing from accrual accounting."],
                ),
            )
            prompt, notes = tasks[variant_index % len(tasks)]
        elif category == "data_analytics":
            tasks = (
                (
                    "A subscription service had 1,250 active customers at the start of a month and 50 cancellations during it. Calculate the monthly customer churn rate and name one segment you would compare.",
                    ["Divide cancellations by starting customers.", "Express the result as a percentage.", "Compare cohorts or segments before interpreting the rate."],
                ),
                (
                    "A product generated $46,200 in monthly revenue from 2,100 active users. Calculate average revenue per active user and name one limitation of this metric.",
                    ["Divide revenue by the active-user count.", "Include the currency unit.", "Consider differences in user mix or the measurement window."],
                ),
            )
            prompt, notes = tasks[variant_index % len(tasks)]
        elif category == "thermodynamics":
            tasks = (
                (
                    "A refrigeration system removes 2,400 kJ of heat while using 600 kJ of work. Calculate its coefficient of performance and state what a higher value indicates.",
                    ["COP is heat removed divided by work input.", "Include the ratio and identify the system boundary.", "Relate the value to useful cooling per unit of work."],
                ),
                (
                    "A simplified system receives 720 kJ of heat and produces 215 kJ of work. Calculate the heat rejected, stating the energy-balance assumption you used.",
                    ["Apply the first-law energy balance.", "Subtract work output from heat input.", "State that changes in stored energy are neglected."],
                ),
            )
            prompt, notes = tasks[variant_index % len(tasks)]
        elif category == "eee":
            tasks = (
                (
                    "A 12 V supply is connected across a 6 ohm resistor. Calculate the current and power, showing the units.",
                    ["Use Ohm's law to calculate current.", "Calculate power using voltage times current or current squared times resistance.", "Keep units consistent."],
                ),
                (
                    "A 1.5 kW motor runs for 4 hours. Calculate its energy use in kWh and identify one factor that could change the actual electrical input.",
                    ["Multiply power in kW by operating time in hours.", "Report energy in kWh.", "Consider efficiency or changing load."],
                ),
            )
            prompt, notes = tasks[variant_index % len(tasks)]
        else:
            topic = _topic_for_number(category, number)
            quantity = 180 + number * 23
            hours = 3 + number % 4
            prompt = (
                f"A {role} operation involving {topic} completes {quantity} units "
                f"of work in {hours} hours. Calculate the average rate per hour, then "
                "explain one assumption or measurement limitation."
            )
            notes = [
                "Divide completed work by elapsed time and include units.",
                f"Relate the result to {topic} or the operating conditions.",
                "Mention variability, measurement limits, or assumptions.",
            ]
        if difficulty == "advanced":
            prompt += " Explain how uncertainty in the inputs could affect your conclusion."
        return {
            "prompt": prompt,
            "notes": notes,
            "question_type": "numerical",
            "sample_input": "",
            "expected_output": "",
            "constraints": [],
            "source": "fallback",
        }

    if category == "finance_accounting":
        if number == 5:
            prompt = (
                "A business has $84,000 in current assets and $42,000 in current "
                "liabilities. Calculate its current ratio and explain one limitation "
                "of using this ratio alone to assess short-term liquidity."
            )
            notes = [
                "Divide current assets by current liabilities.",
                "State the ratio with suitable units or notation.",
                "Explain that asset quality and timing also affect liquidity.",
            ]
        else:
            prompt = (
                "A company reports $120,000 in revenue, $72,000 in direct costs, and "
                "$28,000 in operating expenses. Calculate gross profit, gross margin, "
                "and operating profit. State one assumption in your calculation."
            )
            notes = [
                "Gross profit is revenue minus direct costs.",
                "Gross margin is gross profit divided by revenue.",
                "Operating profit also subtracts operating expenses.",
            ]
    elif category == "data_analytics":
        prompt = (
            "A product page received 1,600 visits and 64 completed sign-ups. "
            "Calculate the sign-up conversion rate as a percentage and name one "
            "additional metric you would review before drawing a conclusion."
        )
        notes = [
            "Divide sign-ups by visits and convert the ratio to a percentage.",
            "Check the measurement window and data quality.",
            "Compare a relevant segment or baseline before interpreting the result.",
        ]
    elif category == "thermodynamics":
        prompt = (
            "A system receives 500 kJ of energy and delivers 175 kJ of useful work. "
            "Calculate its thermal efficiency as a percentage and state what the "
            "remaining energy represents in a simplified energy balance."
        )
        notes = [
            "Efficiency is useful output divided by energy input.",
            "Convert the ratio to a percentage.",
            "Account for losses and the assumptions in the energy balance.",
        ]
    elif category == "eee":
        prompt = (
            "A 24 V device draws 3 A for 2 hours. Calculate its power and the energy "
            "used in watt-hours, showing the units in your answer."
        )
        notes = [
            "Use power = voltage multiplied by current.",
            "Multiply power by time to find watt-hours.",
            "Keep units consistent and state any simplifying assumptions.",
        ]
    else:
        topic = _topic_for_number(category, number)
        prompt = (
            f"A {role} process completes 240 units of work in 6 hours. Calculate "
            f"the average rate per hour, then explain one factor related to {topic} "
            "that could make this average misleading."
        )
        notes = [
            "Divide completed work by elapsed time and include units.",
            f"Relate the result to {topic} or the operating conditions.",
            "Mention variability, measurement limits, or assumptions.",
        ]
    if difficulty == "advanced":
        prompt += " Explain how uncertainty in the inputs could affect your conclusion."
    return {
        "prompt": prompt,
        "notes": notes,
        "question_type": "numerical",
        "sample_input": "",
        "expected_output": "",
        "constraints": [],
        "source": "fallback",
    }


def _general_fallback(
    category: str,
    difficulty: str,
    question_type: str,
    number: int,
    role_name: str = "",
    role_style: str = "auto",
) -> dict:
    """Provide role-aware offline questions for specializations without a full bank."""
    category_info = get_category(category)
    role = role_name or category_info.name
    occurrence = sum(
        get_question_type(category, prior, role_name, role_style) == question_type
        for prior in range(1, number + 1)
    ) - 1
    topic = category_info.topics[occurrence % len(category_info.topics)]
    if question_type == "technical":
        prompt = (
            f"As a {role}, explain the key principles behind {topic} and how you "
            "would apply them to solve a practical problem."
        )
        notes = [
            f"Explain the relevant fundamentals of {topic}.",
            "Connect the principle to a practical decision or procedure.",
            "Mention applicable constraints, quality checks, or safety considerations.",
        ]
    elif occurrence >= len(category_info.topics):
        prompt = (
            f"A teammate asks how {topic} should influence a real decision as a "
            f"{role}. Explain the trade-off you would consider and give a practical "
            "example of applying the principle."
        )
        notes = [
            f"Define the relevant concept in {topic}.",
            "Describe the decision criteria or trade-off involved.",
            "Give a practical example and explain how you would verify the outcome.",
        ]
    else:
        prompt = (
            f"What is an important principle in {topic}, and how does it influence "
            f"effective work as a {role}?"
        )
        notes = [
            f"Define the relevant concept in {topic}.",
            "Explain why it matters in the selected role.",
            "Give a concise example or practical implication.",
        ]
    if difficulty == "advanced":
        prompt += " Compare a reasonable alternative and explain the trade-offs."
    return {
        "prompt": prompt,
        "notes": notes,
        "question_type": question_type,
        "sample_input": "",
        "expected_output": "",
        "constraints": [],
        "source": "fallback",
    }


def get_questions(
    category: str,
    difficulty: str,
    role_name: str = "",
    role_style: str = "auto",
    question_count: int = QUESTIONS_PER_ROUND,
) -> list[dict]:
    """Return a complete typed practice set for one category and difficulty."""
    if question_count not in INTERVIEW_LENGTHS:
        raise ValueError(f"Interview length must be one of {INTERVIEW_LENGTHS}.")
    used_prompts: list[str] = []
    questions = []
    for number in range(1, question_count + 1):
        question = get_fallback_question(
            category, difficulty, number, used_prompts, role_name, role_style
        )
        used_prompts.append(question["prompt"])
        questions.append(question)
    return questions


def get_fallback_question(
    category: str,
    difficulty: str,
    number: int,
    used_prompts: list[str] | tuple[str, ...] = (),
    role_name: str = "",
    role_style: str = "auto",
) -> dict:
    """Return one typed built-in question not already asked in this round."""
    question_type = get_question_type(category, number, role_name, role_style)
    if question_type == "coding":
        question = _coding_fallback(category, difficulty, role_name, number)
    elif question_type in (
        "scenario",
        "problem-solving",
        "situational",
        "behavioral",
    ):
        question = _scenario_fallback(
            category, difficulty, question_type, number, role_name, role_style
        )
    elif question_type == "numerical":
        question = _numerical_fallback(
            category, difficulty, number, role_name, role_style
        )
    elif category not in _BANK:
        question = _general_fallback(
            category, difficulty, question_type, number, role_name, role_style
        )
    else:
        items = _BANK[category][difficulty]
        used = {p.strip().lower() for p in used_prompts}
        for prompt, notes in items:
            if prompt.strip().lower() not in used:
                question = {
                    "prompt": prompt,
                    "notes": list(notes),
                    "question_type": question_type,
                    "sample_input": "",
                    "expected_output": "",
                    "constraints": [],
                    "source": "fallback",
                }
                break
        else:
            question = _general_fallback(
                category, difficulty, question_type, number, role_name, role_style
            )

    question["id"] = f"{category}-{difficulty}-{number}"
    return question
