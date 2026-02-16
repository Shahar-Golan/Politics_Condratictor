import os
import sys
from datetime import datetime, timezone

import psycopg
from dotenv import load_dotenv


def main() -> int:
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    load_dotenv(env_path)
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("ERROR: DATABASE_URL is not set.", file=sys.stderr)
        return 1

    try:
        with psycopg.connect(database_url, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
        now = datetime.now(timezone.utc).isoformat()
        print(f"OK: database connection succeeded at {now}")
        return 0
    except Exception as exc:  # Keep broad to surface connection issues clearly.
        print(f"ERROR: database connection failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
