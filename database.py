import psycopg
import config
import bcrypt
import re


# ============================================================
# DATABASE CONNECTION
# ============================================================

def connect():
    return psycopg.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        dbname=config.DB_DATABASE,
    )


# ============================================================
# DATABASE SETUP
# ============================================================

def setup():
    conn = connect()

    try:
        with conn.cursor() as cursor:

            # ------------------------------------------------
            # USERS TABLE
            # ------------------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255),
                    currency VARCHAR(10) NOT NULL DEFAULT 'INR',
                    date_format VARCHAR(20) NOT NULL DEFAULT 'DD/MM/YYYY',
                    auth_user_id UUID,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # ------------------------------------------------
            # EXPENSES TABLE
            # ------------------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    date DATE NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    amount DECIMAL(10, 2) NOT NULL CHECK (amount >= 0),
                    description VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # ------------------------------------------------
            # USER CATEGORIES TABLE
            # ------------------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_categories (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                    name VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Case-insensitive uniqueness per user.
            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                unique_user_category_name
                ON user_categories (
                    user_id,
                    LOWER(name)
                )
            """)

            # ------------------------------------------------
            # MIGRATION FOR EXISTING DATABASES
            # ------------------------------------------------

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS currency
                VARCHAR(10) NOT NULL DEFAULT 'INR'
            """)

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS date_format
                VARCHAR(20) NOT NULL DEFAULT 'DD/MM/YYYY'
            """)

            # Supabase Auth UUID mapping.
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS auth_user_id UUID
            """)

            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                users_auth_user_id_key
                ON users(auth_user_id)
                WHERE auth_user_id IS NOT NULL
            """)

            # ------------------------------------------------
            # SEED DEFAULT CATEGORIES FOR EXISTING USERS
            # ------------------------------------------------

            cursor.execute("""
                INSERT INTO user_categories (user_id, name)
                SELECT
                    u.id,
                    categories.name
                FROM users u
                CROSS JOIN (
                    VALUES
                        ('Food'),
                        ('Transport'),
                        ('Shopping'),
                        ('Misc')
                ) AS categories(name)
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM user_categories uc
                    WHERE uc.user_id = u.id
                )
            """)

        conn.commit()

    finally:
        conn.close()


def ensure_user_preferences():
    """
    Makes sure preference columns exist for an existing database.
    """

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS currency
                VARCHAR(10) NOT NULL DEFAULT 'INR'
            """)

            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS date_format
                VARCHAR(20) NOT NULL DEFAULT 'DD/MM/YYYY'
            """)

        conn.commit()

    finally:
        conn.close()


def ensure_categories_table():
    """
    Makes sure the user_categories table exists.
    """

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_categories (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL
                        REFERENCES users(id) ON DELETE CASCADE,
                    name VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                unique_user_category_name
                ON user_categories (
                    user_id,
                    LOWER(name)
                )
            """)

        conn.commit()

    finally:
        conn.close()


# ============================================================
# SUPABASE AUTH USER MAPPING
# ============================================================

def get_user_by_auth_id(auth_user_id):
    """Return the local user record linked to a Supabase Auth UUID."""

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    id,
                    name,
                    email,
                    currency,
                    date_format
                FROM users
                WHERE auth_user_id = %s
            """, (auth_user_id,))

            user = cursor.fetchone()

            if user is None:
                return None

            return {
                "id": user[0],
                "name": user[1],
                "email": user[2],
                "currency": user[3],
                "date_format": user[4]
            }

    finally:
        conn.close()


def create_supabase_user(auth_user_id, name, email):
    """Create the local users row for a new Supabase Auth account."""

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO users
                (
                    name,
                    email,
                    password_hash,
                    currency,
                    date_format,
                    auth_user_id
                )
                VALUES (
                    %s,
                    %s,
                    NULL,
                    'INR',
                    'DD/MM/YYYY',
                    %s
                )
                RETURNING
                    id,
                    name,
                    email,
                    currency,
                    date_format
            """, (
                name.strip(),
                email.strip().lower(),
                auth_user_id
            ))

            user = cursor.fetchone()

            # Give every new user the default categories.
            for category in DEFAULT_CATEGORIES:

                cursor.execute("""
                    INSERT INTO user_categories
                    (user_id, name)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    user[0],
                    category
                ))

        conn.commit()

        return {
            "id": user[0],
            "name": user[1],
            "email": user[2],
            "currency": user[3],
            "date_format": user[4]
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_or_create_supabase_user(auth_user_id, name, email):
    """Get an existing local user or create one for a Supabase Auth user."""

    user = get_user_by_auth_id(auth_user_id)

    if user:
        return user

    return create_supabase_user(
        auth_user_id,
        name,
        email
    )


# ============================================================
# EXPENSE FUNCTIONS
# ============================================================

def insert_expense(user_id, date, category, amt, desc):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO expenses
                (user_id, date, category, amount, description)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                user_id,
                date,
                category,
                amt,
                desc
            ))

        conn.commit()

    finally:
        conn.close()


def get_expense(user_id):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id, date, category, amount, description
                FROM expenses
                WHERE user_id = %s
                ORDER BY id
            """, (user_id,))

            return cursor.fetchall()

    finally:
        conn.close()


def get_details(id, user_id):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id, date, category, amount, description
                FROM expenses
                WHERE id = %s
                AND user_id = %s
            """, (
                id,
                user_id
            ))

            return cursor.fetchone()

    finally:
        conn.close()


def delete_details(id, user_id):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                DELETE FROM expenses
                WHERE id = %s
                AND user_id = %s
            """, (
                id,
                user_id
            ))

        conn.commit()

    finally:
        conn.close()


def update_details(
    id,
    user_id,
    date,
    category,
    amt,
    desc
):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                UPDATE expenses
                SET
                    date = %s,
                    category = %s,
                    amount = %s,
                    description = %s
                WHERE id = %s
                AND user_id = %s
            """, (
                date,
                category,
                amt,
                desc,
                id,
                user_id
            ))

        conn.commit()

    finally:
        conn.close()


# ============================================================
# CATEGORY FUNCTIONS
# ============================================================

DEFAULT_CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Misc"
]


def get_categories(user_id):

    ensure_categories_table()

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT name
                FROM user_categories
                WHERE user_id = %s
                ORDER BY LOWER(name)
            """, (user_id,))

            categories = [
                row[0]
                for row in cursor.fetchall()
            ]

            # Safety fallback for an existing user that somehow
            # has no categories.
            if not categories:

                for category in DEFAULT_CATEGORIES:

                    cursor.execute("""
                        INSERT INTO user_categories
                        (user_id, name)
                        VALUES (%s, %s)
                        ON CONFLICT DO NOTHING
                    """, (
                        user_id,
                        category
                    ))

                conn.commit()

                cursor.execute("""
                    SELECT name
                    FROM user_categories
                    WHERE user_id = %s
                    ORDER BY LOWER(name)
                """, (user_id,))

                categories = [
                    row[0]
                    for row in cursor.fetchall()
                ]

            return categories

    finally:
        conn.close()


def add_category(user_id, category_name):

    category_name = str(
        category_name
    ).strip()

    if not category_name:
        return False, "Category name cannot be empty."

    if len(category_name) > 50:
        return False, "Category name cannot exceed 50 characters."

    if not re.match(
        r"^[A-Za-z0-9][A-Za-z0-9 &'_-]*$",
        category_name
    ):
        return False, (
            "Category can only contain letters, numbers, "
            "spaces, &, apostrophes, hyphens and underscores."
        )

    ensure_categories_table()

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id
                FROM user_categories
                WHERE user_id = %s
                AND LOWER(name) = LOWER(%s)
            """, (
                user_id,
                category_name
            ))

            if cursor.fetchone() is not None:
                return False, "That category already exists."

            cursor.execute("""
                INSERT INTO user_categories
                (user_id, name)
                VALUES (%s, %s)
            """, (
                user_id,
                category_name
            ))

        conn.commit()

        return True, (
            f'Category "{category_name}" added successfully.'
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def delete_category(user_id, category_name):

    ensure_categories_table()

    conn = connect()

    try:
        with conn.cursor() as cursor:

            # Do not allow deletion if existing expenses use it.
            cursor.execute("""
                SELECT COUNT(*)
                FROM expenses
                WHERE user_id = %s
                AND category = %s
            """, (
                user_id,
                category_name
            ))

            usage_count = cursor.fetchone()[0]

            if usage_count > 0:
                return False, (
                    f'Cannot delete "{category_name}" because '
                    f'{usage_count} expense(s) use this category.'
                )

            cursor.execute("""
                DELETE FROM user_categories
                WHERE user_id = %s
                AND name = %s
                RETURNING id
            """, (
                user_id,
                category_name
            ))

            deleted = cursor.fetchone()

            if deleted is None:
                return False, "Category was not found."

        conn.commit()

        return True, (
            f'Category "{category_name}" deleted successfully.'
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# LEGACY SEARCH FUNCTIONS
# ============================================================

def search_details_by_ID(search):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id, date, category, amount, description
                FROM expenses
                WHERE id = %s
            """, (search,))

            return cursor.fetchall()

    finally:
        conn.close()


def search_details_by_category(search):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id, date, category, amount, description
                FROM expenses
                WHERE category = %s
            """, (search,))

            return cursor.fetchall()

    finally:
        conn.close()


def search_details_by_amount(search):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT id, date, category, amount, description
                FROM expenses
                WHERE amount = %s
            """, (search,))

            return cursor.fetchall()

    finally:
        conn.close()


# ============================================================
# DYNAMIC SEARCH
# ============================================================

def dynamic_search(
    user_id,
    id_min,
    id_max,
    date_from,
    date_to,
    categories,
    amount_min,
    amount_max,
    description,
    sort
):

    SORT_OPTIONS = {
        "Newest First": "date DESC",
        "Oldest First": "date ASC",
        "Highest Amount": "amount DESC",
        "Lowest Amount": "amount ASC",
    }

    query = """
        SELECT id, date, category, amount, description
        FROM expenses
        WHERE user_id = %s
    """

    params = [user_id]

    if id_min:
        query += " AND id >= %s"
        params.append(id_min)

    if id_max:
        query += " AND id <= %s"
        params.append(id_max)

    if date_from:
        query += " AND date >= %s"
        params.append(date_from)

    if date_to:
        query += " AND date <= %s"
        params.append(date_to)

    if categories:

        placeholders = ",".join(
            ["%s"] * len(categories)
        )

        query += (
            f" AND category IN ({placeholders})"
        )

        params.extend(categories)

    if amount_min > 0:
        query += " AND amount >= %s"
        params.append(amount_min)

    if amount_max > 0:
        query += " AND amount <= %s"
        params.append(amount_max)

    if description:

        query += " AND description ILIKE %s"

        params.append(
            f"%{description}%"
        )

    if sort != "None" and sort in SORT_OPTIONS:

        query += (
            f" ORDER BY {SORT_OPTIONS[sort]}"
        )

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                params
            )

            return cursor.fetchall()

    finally:
        conn.close()


# ============================================================
# AUTHENTICATION
# ============================================================

def create_user(name, email, password):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            password_hash = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            cursor.execute("""
                INSERT INTO users
                (
                    name,
                    email,
                    password_hash,
                    currency,
                    date_format
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                name,
                email,
                password_hash,
                "INR",
                "DD/MM/YYYY"
            ))

            user_id = cursor.fetchone()[0]

            # Give every new user the default categories.
            for category in DEFAULT_CATEGORIES:

                cursor.execute("""
                    INSERT INTO user_categories
                    (user_id, name)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    user_id,
                    category
                ))

        conn.commit()

        return user_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def authenticate_user(email, password):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    id,
                    name,
                    email,
                    password_hash,
                    currency,
                    date_format
                FROM users
                WHERE email = %s
            """, (email,))

            user = cursor.fetchone()

            if user is None:
                return None

            (
                user_id,
                name,
                user_email,
                password_hash,
                currency,
                date_format
            ) = user

            if bcrypt.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8")
            ):

                return {
                    "id": user_id,
                    "name": name,
                    "email": user_email,
                    "currency": currency,
                    "date_format": date_format
                }

            return None

    finally:
        conn.close()


# ============================================================
# USER PREFERENCES
# ============================================================

def get_user_preferences(user_id):

    ensure_user_preferences()

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT currency, date_format
                FROM users
                WHERE id = %s
            """, (user_id,))

            result = cursor.fetchone()

            if result is None:
                return {
                    "currency": "INR",
                    "date_format": "DD/MM/YYYY"
                }

            return {
                "currency": result[0],
                "date_format": result[1]
            }

    finally:
        conn.close()


def update_user_preferences(
    user_id,
    currency,
    date_format
):

    ensure_user_preferences()

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                UPDATE users
                SET
                    currency = %s,
                    date_format = %s
                WHERE id = %s
            """, (
                currency,
                date_format,
                user_id
            ))

        conn.commit()

    finally:
        conn.close()


# ============================================================
# PASSWORD
# ============================================================

def validate_password(password):

    if len(password) < 8:
        return False, (
            "Password must be at least 8 characters."
        )

    if not re.search(r"[A-Z]", password):
        return False, (
            "Password must contain at least one uppercase letter."
        )

    if not re.search(r"[a-z]", password):
        return False, (
            "Password must contain at least one lowercase letter."
        )

    if not re.search(r"\d", password):
        return False, (
            "Password must contain at least one number."
        )

    return True, ""


def change_password(
    user_id,
    current_password,
    new_password
):

    conn = connect()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT password_hash
                FROM users
                WHERE id = %s
            """, (user_id,))

            result = cursor.fetchone()

            if result is None:
                return False, (
                    "User account was not found."
                )

            stored_hash = result[0]

            # --------------------------------------------
            # CHECK CURRENT PASSWORD
            # --------------------------------------------

            if not bcrypt.checkpw(
                current_password.encode("utf-8"),
                stored_hash.encode("utf-8")
            ):
                return False, (
                    "Current password is incorrect."
                )

            # --------------------------------------------
            # VALIDATE NEW PASSWORD
            # --------------------------------------------

            valid, message = validate_password(
                new_password
            )

            if not valid:
                return False, message

            # --------------------------------------------
            # PREVENT SAME PASSWORD
            # --------------------------------------------

            if bcrypt.checkpw(
                new_password.encode("utf-8"),
                stored_hash.encode("utf-8")
            ):
                return False, (
                    "New password must be different "
                    "from your current password."
                )

            # --------------------------------------------
            # HASH NEW PASSWORD
            # --------------------------------------------

            new_hash = bcrypt.hashpw(
                new_password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            # --------------------------------------------
            # UPDATE DATABASE
            # --------------------------------------------

            cursor.execute("""
                UPDATE users
                SET password_hash = %s
                WHERE id = %s
            """, (
                new_hash,
                user_id
            ))

        conn.commit()

        return True, (
            "Password updated successfully."
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
