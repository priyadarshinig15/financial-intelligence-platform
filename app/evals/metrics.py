from app.sql.text_to_sql import guard_select_sql


def evaluate_answer(
    question: str,
    answer: str,
    citations: list[str],
    generated_sql: str | None,
) -> dict[str, float | bool]:
    question_terms = {term for term in question.lower().split() if len(term) > 3}
    answer_lower = answer.lower()
    coverage = (
        sum(1 for term in question_terms if term.strip("?,.") in answer_lower) / max(len(question_terms), 1)
    )
    completeness = min(1.0, len(answer.split()) / 80)
    citation_score = min(1.0, len(citations) / 3)
    sql_safe = True if generated_sql is None else guard_select_sql(generated_sql).is_safe

    groundedness = min(1.0, (citation_score * 0.65) + (coverage * 0.35))

    return {
        "answer_completeness": round(completeness, 3),
        "question_coverage": round(coverage, 3),
        "citation_score": round(citation_score, 3),
        "groundedness": round(groundedness, 3),
        "sql_safe": sql_safe,
    }
