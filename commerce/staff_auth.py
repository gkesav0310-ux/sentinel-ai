
import re

from psycopg.errors import UniqueViolation

from commerce.db import get_connection
from commerce.auth import (
    hash_password,
    verify_password,
    normalize_email
)


ALLOWED_ROLES = {
    "ADMIN",
    "SUPPORT_AGENT",
    "ORDER_MANAGER"
}


def bootstrap_admin(full_name, email, password):
    """
    Creates the first ADMIN account only.
    It never resets or replaces an existing admin.
    """

    full_name = full_name.strip()

    if len(full_name) < 2:
        raise ValueError("Enter a valid admin name.")

    email = normalize_email(email)
    password_hash = hash_password(password)

    try:
        with get_connection() as conn:

            # Prevent two simultaneous first-admin registrations.
            conn.execute(
                "SELECT pg_advisory_xact_lock(782451)"
            )

            existing_admin = conn.execute(
                """
                SELECT id
                FROM staff_users
                WHERE role = 'ADMIN'
                LIMIT 1
                """
            ).fetchone()

            if existing_admin:
                return None

            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO staff_users (
                        full_name,
                        email,
                        password_hash,
                        role
                    )
                    VALUES (%s, %s, %s, 'ADMIN')
                    RETURNING id, full_name, email, role
                    """,
                    (full_name, email, password_hash)
                )

                return cur.fetchone()

    except UniqueViolation as exc:
        raise ValueError(
            "A staff account with this email already exists."
        ) from exc


def authenticate_staff(email, password):

    email = normalize_email(email)

    with get_connection() as conn:
        staff = conn.execute(
            """
            SELECT
                id,
                full_name,
                email,
                password_hash,
                role,
                is_active
            FROM staff_users
            WHERE email = %s
            """,
            (email,)
        ).fetchone()

    if not staff:
        return None

    if not staff["is_active"]:
        return None

    if not verify_password(password, staff["password_hash"]):
        return None

    return {
        "id": staff["id"],
        "full_name": staff["full_name"],
        "email": staff["email"],
        "role": staff["role"]
    }


def get_staff_by_id(staff_id):

    with get_connection() as conn:
        staff = conn.execute(
            """
            SELECT id, full_name, email, role
            FROM staff_users
            WHERE id = %s
              AND is_active = TRUE
            """,
            (staff_id,)
        ).fetchone()

    return staff


def create_staff_user(
    actor_id,
    full_name,
    email,
    password,
    role
):
    """
    Only an active ADMIN can create staff accounts.
    """

    full_name = full_name.strip()
    email = normalize_email(email)
    role = role.strip().upper()

    if len(full_name) < 2:
        raise ValueError("Enter a valid staff name.")

    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid staff role.")

    password_hash = hash_password(password)

    try:
        with get_connection() as conn:

            actor = conn.execute(
                """
                SELECT id
                FROM staff_users
                WHERE id = %s
                  AND role = 'ADMIN'
                  AND is_active = TRUE
                """,
                (actor_id,)
            ).fetchone()

            if not actor:
                raise PermissionError(
                    "Only an active admin can create staff accounts."
                )

            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO staff_users (
                        full_name,
                        email,
                        password_hash,
                        role
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING id, full_name, email, role
                    """,
                    (full_name, email, password_hash, role)
                )

                return cur.fetchone()

    except UniqueViolation as exc:
        raise ValueError(
            "A staff account with this email already exists."
        ) from exc


def list_staff_users(actor_id):
    """
    Only an active ADMIN can view staff accounts.
    """

    with get_connection() as conn:

        actor = conn.execute(
            """
            SELECT id
            FROM staff_users
            WHERE id = %s
              AND role = 'ADMIN'
              AND is_active = TRUE
            """,
            (actor_id,)
        ).fetchone()

        if not actor:
            raise PermissionError(
                "Only an active admin can view staff accounts."
            )

        staff = conn.execute(
            """
            SELECT
                id,
                full_name,
                email,
                role,
                is_active,
                created_at
            FROM staff_users
            ORDER BY id
            """
        ).fetchall()

    return staff
