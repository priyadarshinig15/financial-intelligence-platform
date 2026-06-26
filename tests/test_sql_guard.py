from app.sql.text_to_sql import extract_sql, guard_select_sql


def test_guard_accepts_select() -> None:
    verdict = guard_select_sql("SELECT ticker, metric FROM financial_metrics LIMIT 5")
    assert verdict.is_safe


def test_guard_rejects_mutation() -> None:
    verdict = guard_select_sql("DELETE FROM financial_metrics")
    assert not verdict.is_safe


def test_extract_sql_from_fence() -> None:
    sql = extract_sql("```sql\nSELECT * FROM financial_metrics\n```")
    assert sql == "SELECT * FROM financial_metrics"
