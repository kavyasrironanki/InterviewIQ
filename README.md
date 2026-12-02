# InterviewIQ

InterviewIQ is a beginner-friendly, role-based interview practice app. It runs in the browser with Python and Streamlit, and generates one question at a time with Google's Gemini API.

Choose a career domain, specialization, difficulty, and interview length of 5, 10, or 15 questions. Programming rounds include conceptual, coding, scenario-based, and problem-solving questions. Engineering and data roles can include technical or numerical questions, while business and professional roles focus on situational and behavioral questions. Coding questions include a problem statement, sample input/output, and constraints. Answers stay in the browser session.

The app uses Gemini to generate questions and answer-specific follow-up challenges, then evaluates the complete interview after submission. Generated questions are constrained to the scheduled type and validated; if Gemini cannot provide a usable response after one retry, InterviewIQ uses a matching built-in question. The final report includes an overall score, per-question scores and feedback, follow-up responses, improved model answers, missing concepts, improvement areas, and preparation recommendations. Unanswered questions receive zero credit. Coding answers and model solutions are reviewed logically and are never executed. If Gemini is unavailable or the API quota is reached, the app shows a retry-friendly message.

## Categories

| Domain | Specializations |
| --- | --- |
| Computer Science | Python, Java, C++, Data Structures & Algorithms, DBMS, Operating Systems, Web Development |
| AI and Data | AI / ML, Data Science, Data Analytics, Deep Learning |
| IT and Infrastructure | Cybersecurity, Networking, Cloud Computing, DevOps |
| Electronics | ECE, EEE, VLSI, Embedded Systems, IoT |
| Mechanical Engineering | CAD, Manufacturing, Thermodynamics, Robotics |
| Civil Engineering | Structural Engineering, Construction, Surveying |
| Business and Management | Business and Management |
| Finance and Accounting | Finance and Accounting |
| Marketing and Sales | Marketing and Sales |
| HR and Recruitment | HR and Recruitment |
| Custom Role | Enter a branch, specialization, or job title and choose or auto-detect its interview style |

Each category supports Beginner, Intermediate, and Advanced difficulty.

## Project structure

```
InterviewIQ/
├── app.py                     # Streamlit entry point
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml            # Theme. Secrets stay out of git.
└── interviewiq/
    ├── config.py              # Branding, categories, difficulty levels
    ├── questions.py           # Question types and built-in fallback questions
    ├── gemini.py              # Gemini question generation and API errors
    ├── coach.py               # Practice notes
    ├── state.py               # Session state and starting a round
    └── ui/
        ├── styles.py          # Layout and visual style
        ├── sidebar.py         # Welcome, resume, summary
        ├── welcome.py         # Branded welcome page
        ├── setup.py           # Category, difficulty, Start Interview
        ├── interview.py       # Question flow
        ├── evaluation.py      # Final interview feedback display
        └── summary.py         # Round recap
```

## Run the app

Use Python 3.10 or newer.

**Windows (PowerShell)**

```powershell
cd path\to\InterviewIQ
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

**macOS or Linux**

```bash
cd path/to/InterviewIQ
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL, usually [http://localhost:8501](http://localhost:8501).

## Configure Gemini

Create `.streamlit/secrets.toml` and add your API key locally:

```toml
GEMINI_API_KEY = "your-key"
```

Never commit this file. It is excluded by `.gitignore`. The app shows a helpful message if the key is missing or Gemini's quota is reached.
If final-report generation fails unexpectedly, sanitized provider diagnostics are written to the Streamlit server logs; credentials are redacted.

## How a round works

1. On the welcome page, choose a domain and specialization. For **Custom Role**, enter a role title and select a question style or use auto-detect.
2. Choose **Beginner**, **Intermediate**, or **Advanced**, and choose a round length of **5**, **10**, or **15** questions. Beginner and 5 questions start selected.
3. Press **Start Interview**.
4. Answer each question and choose **Save Answer**. Gemini creates one follow-up challenge based on your response; answer it before moving on if you want it included in your feedback. Use **Next Question**, **Previous**, and **Show Practice Notes** to navigate. Main answers and follow-up responses are saved as you move through the round.
5. On the final question, choose **Submit Interview & Get Final Feedback**. Gemini evaluates the full round and opens a report with an overall score, feedback for each question and follow-up, and a stronger model answer with an explanation. Unanswered questions are clearly marked and receive zero credit. Model answers are examples for practice; personalize HR examples to reflect your own experience.

The sidebar can return you to the welcome page, resume a round, or open the summary. Refreshing the page clears the session. Gemini is asked not to repeat previous questions in the same round, and close repeats are rejected.

## License

This practice project is provided as-is for learning.
