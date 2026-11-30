"""Practice notes used by generated and built-in interview questions."""


def local_notes(question: dict) -> list[str]:
    """Return the built-in talking points for one question."""
    return list(question.get("notes", []))
