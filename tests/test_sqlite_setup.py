from sqlalchemy import text


def test_sqlite_temp_database_round_trips_and_rollbacks(tmp_path):
    from job_hunter.infrastructure.sqlite import create_sqlite_engine, create_tables

    database = tmp_path / "jobhunter-test.sqlite3"
    engine = create_sqlite_engine(database)
    create_tables(engine)

    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE IF NOT EXISTS smoke_test (id INTEGER PRIMARY KEY, value TEXT)"))
        connection.execute(text("INSERT INTO smoke_test (value) VALUES (:value)"), {"value": "ok"})

    with engine.connect() as connection:
        value = connection.execute(text("SELECT value FROM smoke_test")).scalar_one()

    assert value == "ok"

    try:
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO smoke_test (value) VALUES (:value)"), {"value": "must-roll-back"})
            raise RuntimeError("simulated failure")
    except RuntimeError:
        pass

    with engine.connect() as connection:
        count = connection.execute(text("SELECT COUNT(*) FROM smoke_test WHERE value = 'must-roll-back'")).scalar_one()

    assert count == 0
