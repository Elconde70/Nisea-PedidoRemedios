from pathlib import Path

from app import create_app
from app.extensions import db


def test_migration_upgrade_from_empty_sqlite(tmp_path):
    database_path = tmp_path / "migration.sqlite"
    app = create_app(
        "testing",
        {"SQLALCHEMY_DATABASE_URI": f"sqlite:///{database_path.as_posix()}"},
    )

    runner = app.test_cli_runner()
    result = runner.invoke(args=["db", "upgrade"])

    assert result.exit_code == 0, result.output

    with app.app_context():
        inspector = db.inspect(db.engine)
        tables = set(inspector.get_table_names())

    assert Path(database_path).exists()
    assert {
        "patients",
        "doctors",
        "medications",
        "medication_presentations",
        "medication_requests",
        "medication_request_items",
        "outbox_messages",
        "audit_events",
        "alembic_version",
    }.issubset(tables)
