# db_service.py
# All database queries live here — nowhere else.
# Routes and services never write raw SQL — they call these functions.
#
# On localhost: connects to local PostgreSQL
# On Azure:     same code, different DATABASE_URL in environment variables

import psycopg2
import psycopg2.extras
from fastapi import HTTPException
from src.config import settings
from src.models.schemas import Deadline


def get_connection():
    """Opens a fresh database connection. Used by every function below."""
    try:
        conn = psycopg2.connect(settings.database_url)
        return conn
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection failed: {str(e)}",
        )


class DBService:
    @staticmethod
    def save_upload(user_id: str, file_name: str, blob_url: str = "") -> dict:
        """Record that a user uploaded a PDF, including the Azure Blob Storage URL."""
        conn = get_connection()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO uploads (user_id, file_name, blob_url, processed)
                    VALUES (%s, %s, %s, true)
                    RETURNING id
                    """,
                    (user_id, file_name, blob_url),
                )
                result = cur.fetchone()
                conn.commit()
                return dict(result)
        finally:
            conn.close()

    @staticmethod
    def get_deadlines(user_id: str) -> list[dict]:
        """Get all deadlines for a user, ordered by due date."""
        conn = get_connection()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT 
                        id::text,
                        case_name as case_reference,
                        description,
                        due_date::text as date,
                        synced_to_calendar
                    FROM deadlines
                    WHERE user_id = %s
                    ORDER BY due_date ASC
                    """,
                    (user_id,),
                )
                return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def save_deadlines(user_id: str, deadlines: list[Deadline]) -> list[dict]:
        """Save a list of confirmed deadlines to the database."""
        conn = get_connection()
        saved = []
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                for d in deadlines:
                    cur.execute(
                        """
                        INSERT INTO deadlines (user_id, case_name, description, due_date)
                        VALUES (%s, %s, %s, %s)
                        RETURNING id::text
                        """,
                        (user_id, d.case_reference or "Unknown Case", d.description, d.date),
                    )
                    saved.append(dict(cur.fetchone()))
                conn.commit()
                return saved
        finally:
            conn.close()

    @staticmethod
    def delete_deadline(deadline_id: str, user_id: str) -> None:
        """Delete a deadline — only if it belongs to this user."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM deadlines WHERE id = %s AND user_id = %s",
                    (deadline_id, user_id),
                )
                conn.commit()
        finally:
            conn.close()


db_service = DBService()
