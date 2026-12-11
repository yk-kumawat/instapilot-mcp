
import sqlite3
from pathlib import Path

import pytest


@pytest.fixture
def db():
    sql = Path(
        "migrations/0001_create_scheduled_posts.sql"
    ).read_text(encoding="utf-8")

    connection = sqlite3.connect(":memory:")
    connection.executescript(sql)

    yield connection

    connection.close()


def test_scheduled_posts_table_exists(db):
    result = db.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'scheduled_posts'
        """
    ).fetchone()

    assert result is not None


def test_reject_invalid_media_type(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO scheduled_posts (
                id, media_type, media_url,
                scheduled_at, created_at, updated_at
            )
            VALUES ('1', 'VIDEO', 'https://example.com/a.jpg',
                    '2026-12-10T15:30:00Z',
                    '2026-12-09T15:30:00Z',
                    '2026-12-09T15:30:00Z')
            """
        )


def test_reject_invalid_status(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO scheduled_posts (
                id, media_type, media_url,
                scheduled_at, status, created_at, updated_at
            )
            VALUES ('2', 'IMAGE', 'https://example.com/a.jpg',
                    '2026-12-10T15:30:00Z',
                    'invalid', '2026-12-09T15:30:00Z',
                    '2026-12-09T15:30:00Z')
            """
        )


def test_reject_negative_retry_count(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO scheduled_posts (
                id, media_type, media_url,
                scheduled_at, retry_count, created_at, updated_at
            )
            VALUES ('3', 'IMAGE', 'https://example.com/a.jpg',
                    '2026-12-10T15:30:00Z',
                    -1, '2026-12-09T15:30:00Z',
                    '2026-12-09T15:30:00Z')
            """
        )
