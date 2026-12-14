import os
import secrets
import sys

from db import get_connection

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")     

def main():
    if len(sys.argv) != 3:
        print('Usage: python src/add_user.py "Name" email@example.com')
        sys.exit(1)

    name, email = sys.argv[1], sys.argv[2]
    token = secrets.token_urlsafe(16)

    with get_connection() as conn:
        user_token = conn.execute(
            """
            INSERT INTO users(name, email, token)
            VALUES (%s,%s,%s)
            ON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name
            RETURNING token
            """,
            (name, email, token)
        ).fetchone()["token"]

    print(f"{name}'s link: {BASE_URL}/u/{user_token}")


if __name__ == "__main__":
    main()