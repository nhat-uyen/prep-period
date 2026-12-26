from sqlalchemy import create_engine, text

from app.database.database import migrate_problems_uid


def test_migrate_problems_uid_adds_and_backfills_uid():
    engine = create_engine("sqlite://")
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE TABLE problems (id INTEGER PRIMARY KEY, problem TEXT)"
            )
            connection.exec_driver_sql(
                "INSERT INTO problems (problem) VALUES ('first'), ('second')"
            )

        migrate_problems_uid(engine)
        migrate_problems_uid(engine)

        with engine.connect() as connection:
            uids = connection.execute(text("SELECT uid FROM problems")).scalars().all()

        assert len(uids) == 2
        assert all(uids)
        assert len(set(uids)) == 2
    finally:
        engine.dispose()
