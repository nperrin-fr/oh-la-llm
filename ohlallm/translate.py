"""Turn a plain-language request into a single petit-db SQL statement.

The actual model call is injectable: pass your own `complete(messages) -> str`
to translate() and you can drive the whole thing offline, which is how the
tests run.
"""

import re

from .client import chat

SYSTEM = """You translate a natural-language request into ONE SQL statement for a
tiny database (petit-db). Use only this dialect:

  CREATE TABLE t (col type, ...)        types: int, float, str, bool
  CREATE INDEX ON t (col)               hash index, speeds up equality filters
  INSERT INTO t [(cols)] VALUES (...)
  SELECT * | cols | COUNT(*) FROM t [WHERE col <op> value [AND ...]] [ORDER BY col [ASC|DESC]] [LIMIT n]
  UPDATE t SET col = value [, ...] [WHERE ...]
  DELETE FROM t [WHERE ...]
  EXPLAIN SELECT ...                    show the planner's access path
  DROP TABLE t

Operators allowed in WHERE: = != < <= > >=, joined with AND.

Rules:
- Output ONLY the SQL statement. No prose, no explanation, no markdown fences.
- Use only the tables and columns given in the schema.
- Quote string values with single quotes.
- Use COUNT(*) for "how many" questions; UPDATE to change rows; EXPLAIN when the
  request asks whether a query uses an index or how it runs.
- There are no joins. If the request can't be expressed in this dialect, output
  exactly: -- unsupported
"""


def render_schema(schema):
    """schema is {table: {column: type}} -> a compact text description."""
    lines = []
    for table, cols in schema.items():
        coldefs = ", ".join(f"{c} {t}" for c, t in cols.items())
        lines.append(f"{table}({coldefs})")
    return "\n".join(lines)


def build_messages(request, schema):
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content":
            f"Schema:\n{render_schema(schema)}\n\nRequest: {request}\n\nSQL:"},
    ]


def clean_sql(text):
    """Strip markdown fences / trailing semicolons and keep the first statement."""
    text = text.strip()
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()
    text = text.split(";")[0].strip()
    return text


def translate(request, schema, *, complete=None, **kwargs):
    """Translate `request` against `schema` into one SQL statement.

    `complete` is a function(messages) -> str. By default it calls a real
    OpenAI-compatible endpoint; pass your own to avoid the network.
    Extra kwargs (model, base_url, api_key, ...) are forwarded to the client.
    """
    messages = build_messages(request, schema)
    if complete is None:
        def complete(msgs):
            return chat(msgs, **kwargs)
    return clean_sql(complete(messages))
