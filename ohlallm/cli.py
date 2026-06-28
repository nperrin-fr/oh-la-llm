"""Command line: describe what you want, get SQL back.

    export OPENAI_API_KEY=...
    python -m ohlallm "people over 40 in Lausanne, oldest first"
    python -m ohlallm --schema myschema.json "delete everyone under 18"
"""

import argparse
import json
import sys

from .translate import translate

# A small default schema so the tool does something out of the box.
DEFAULT_SCHEMA = {
    "people": {"name": "str", "age": "int", "city": "str"},
}


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ohlallm",
        description="Translate human language into a petit-db SQL statement.",
    )
    p.add_argument("request", nargs="+", help="what you want, in plain language")
    p.add_argument("--schema", help="path to a JSON schema file {table: {col: type}}")
    p.add_argument("--model", help="model name (or set OHLALLM_MODEL)")
    args = p.parse_args(argv)

    schema = DEFAULT_SCHEMA
    if args.schema:
        with open(args.schema, encoding="utf-8") as f:
            schema = json.load(f)

    request = " ".join(args.request)
    try:
        sql = translate(request, schema, model=args.model)
    except Exception as e:  # client/network errors, surfaced plainly
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(sql)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
