from dayflow.config import database_path


def test_database_path_override(monkeypatch, tmp_path):
    expected = tmp_path / "dayflow.sqlite3"
    monkeypatch.setenv("DAYFLOW_DATABASE", str(expected))
    assert database_path() == expected
