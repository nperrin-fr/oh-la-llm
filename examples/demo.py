"""How it fits together.

The first part runs offline with a canned "model" so you can see the shape
without any API key. The second part shows the real call you'd make.

    python examples/demo.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ohlallm import translate

SCHEMA = {"people": {"name": "str", "age": "int", "city": "str"}}


def offline():
    # A stand-in for the LLM: maps a couple of requests to SQL.
    canned = {
        "everyone over 40, oldest first":
            "SELECT * FROM people WHERE age > 40 ORDER BY age DESC",
        "names of people in Lausanne":
            "SELECT name FROM people WHERE city = 'Lausanne'",
        "how many people live in Geneva":
            "SELECT COUNT(*) FROM people WHERE city = 'Geneva'",
        "move everyone in Geneva to Lausanne":
            "UPDATE people SET city = 'Lausanne' WHERE city = 'Geneva'",
    }

    def fake_model(messages):
        request = messages[1]["content"].split("Request: ")[1].split("\n")[0]
        return canned.get(request, "-- unsupported")

    print("offline (canned model):")
    for request in canned:
        sql = translate(request, SCHEMA, complete=fake_model)
        print(f"  {request!r}\n    -> {sql}")


def real():
    print("\nreal call (needs OPENAI_API_KEY):")
    if not os.environ.get("OPENAI_API_KEY"):
        print("  (skipped — set OPENAI_API_KEY, optionally OPENAI_BASE_URL / OHLALLM_MODEL)")
        return
    sql = translate("people under 30 in Geneva, alphabetical", SCHEMA)
    print(f"  -> {sql}")


if __name__ == "__main__":
    offline()
    real()
