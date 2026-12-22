
import base64
import hashlib
import hmac
import re
import secrets

from psycopg.errors import UniqueViolation

from commerce.db import get_connection


# --------------------------------------------------
# PASSWORD SECURITY
# --------------------------------------------------

PBKDF2_ITERATIONS = 310_000


def hash_password(password):

    if not isinstance(password, str) or len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS
    )

    encoded_salt = base64.urlsafe_b64encode(
        salt
    ).decode("ascii")

    encoded_hash = base64.urlsafe_b64encode(
        password_hash
    ).decode("ascii")

    return (
        f"pbkdf2_sha256${PBKDF2_ITERATIONS}"
        f"${encoded_salt}${encoded_hash}"
    )


def verify_password(password, stored_hash):

    try:
        algorithm, iterations, salt, expected_hash = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations)

        if not 100_000 <= iterations <= 1_000_000:
            return False

        decoded_salt = base64.urlsafe_b64decode(salt)

        decoded_hash = base64.urlsafe_b64decode(
            expected_hash
        )

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            decoded_salt,
            iterations
        )

        return hmac.compare_digest(
            actual_hash,
            decoded_hash
        )

    except (ValueError, TypeError, AttributeError):
        return False


# --------------------------------------------------
# INPUT VALIDATION
# --------------------------------------------------

def normalize_email(email):

    email = email.strip().lower()

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        raise ValueError("Enter a valid email address.")

    return email


def normalize_mobile(mobile):

    mobile = mobile.strip()

    if not re.fullmatch(
        r"\+?[0-9\s\-()]+",
        mobile
    ):
        raise ValueError("Enter a valid mobile number.")

    normalized = re.sub(r"[\s\-()]", "", mobile)

    digits = normalized.lstrip("+")

    if not 8 <= len(digits) <= 15:
        raise ValueError(
            "Mobile number must contain 8–15 digits."
        )

    return normalized


# --------------------------------------------------
# CUSTOMER REGISTRATION
# --------------------------------------------------

def register_customer(
    full_name,
    email,
    mobile,
    password
):

    full_name = full_name.strip()

    if len(full_name) < 2:
        raise ValueError("Enter your full name.")

    email = normalize_email(email)

    mobile = normalize_mobile(mobile)

    password_hash = hash_password(password)

    try:

        with get_connection() as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    INSERT INTO customers (
                        full_name,
                        email,
                        mobile,
                        password_hash
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING id, full_name, email, mobile
                    """,
                    (
                        full_name,
                        email,
                        mobile,
                        password_hash
                    )
                )

                customer = cur.fetchone()

        return customer

    except UniqueViolation as exc:

        raise ValueError(
            "An account with this email or mobile "
            "number already exists."
        ) from exc


# --------------------------------------------------
# CUSTOMER LOGIN
# --------------------------------------------------

def authenticate_customer(email, password):

    email = normalize_email(email)

    with get_connection() as conn:

        customer = conn.execute(
            """
            SELECT
                id,
                full_name,
                email,
                mobile,
                password_hash,
                is_active
            FROM customers
            WHERE email = %s
            """,
            (email,)
        ).fetchone()

    if not customer:
        return None

    if not customer["is_active"]:
        return None

    if not verify_password(
        password,
        customer["password_hash"]
    ):
        return None

    return {
        "id": customer["id"],
        "full_name": customer["full_name"],
        "email": customer["email"],
        "mobile": customer["mobile"]
    }


# --------------------------------------------------
# GET CUSTOMER PROFILE
# --------------------------------------------------

def get_customer_by_id(customer_id):

    with get_connection() as conn:

        customer = conn.execute(
            """
            SELECT
                id,
                full_name,
                email,
                mobile,
                created_at
            FROM customers
            WHERE id = %s
              AND is_active = TRUE
            """,
            (customer_id,)
        ).fetchone()

    return customer
