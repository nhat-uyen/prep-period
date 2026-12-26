"""Configuration for the SQLAlchemy database connection."""

from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///prep_period.db"

# an SQLAlchemy engine is what holds the connection to the database and using check_same_thread=False allows FastAPI to use the same SQLite database connection in different threads.
# This is necessary as one single request from FastAPI could use multiple threads to handle the request, and SQLite does not allow multiple threads to use the same connection by default.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()


def migrate_problems_uid(bind: Engine = engine) -> None:
    with bind.begin() as connection:
        columns = {column["name"] for column in inspect(connection).get_columns("problems")}
        if "uid" not in columns:
            connection.exec_driver_sql("ALTER TABLE problems ADD COLUMN uid VARCHAR")

        connection.exec_driver_sql(
            """
            UPDATE problems
            SET uid = lower(hex(randomblob(16)))
            WHERE uid IS NULL OR uid = ''
            """
        )
        connection.exec_driver_sql(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_problems_uid ON problems (uid)"
        )


def drop_reflection_tables(bind: Engine = engine) -> None:
    with bind.begin() as connection:
        existing_tables = set(inspect(connection).get_table_names())
        if "activity_reflection" in existing_tables:
            connection.exec_driver_sql("DROP TABLE activity_reflection")
        if "reflections" in existing_tables:
            connection.exec_driver_sql("DROP TABLE reflections")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
