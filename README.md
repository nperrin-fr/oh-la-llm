# oh-la-llm

Plain language in, database operators out. You describe what you want; an LLM
turns it into a single SQL statement in [petit-db](https://github.com/nperrin-fr/petit-db)'s
little dialect.

It talks to any **OpenAI-compatible** `/v1/chat/completions` endpoint — OpenAI,
Together, a local vLLM/Ollama server, whatever — over stdlib `urllib`, so there's
nothing to install.

A small experiment in the boring-but-useful direction: not "chat with your
database", just a thin, honest translation step you can read end to end.

## Setup

```
export OPENAI_API_KEY=...
export OPENAI_BASE_URL=https://api.openai.com/v1   # or e.g. https://api.together.xyz/v1
export OHLALLM_MODEL=gpt-4o-mini                    # whatever your endpoint serves
```

## Use it

From the shell:

```
python -m ohlallm "everyone over 40, oldest first"
# -> SELECT * FROM people WHERE age > 40 ORDER BY age DESC

python -m ohlallm "how many people live in Lausanne"
# -> SELECT COUNT(*) FROM people WHERE city = 'Lausanne'

python -m ohlallm "move everyone in Geneva to Lausanne"
# -> UPDATE people SET city = 'Lausanne' WHERE city = 'Geneva'

python -m ohlallm --schema schema.json "delete people under 18"
# -> DELETE FROM people WHERE age < 18
```

It knows petit-db's whole little dialect — `CREATE TABLE` / `CREATE INDEX`,
`INSERT`, `SELECT` (with `COUNT(*)`), `UPDATE`, `DELETE`, `EXPLAIN`, `DROP TABLE`
— and is told to answer `-- unsupported` rather than reach for anything outside
it (there are no joins).

From Python:

```python
from ohlallm import translate

schema = {"people": {"name": "str", "age": "int", "city": "str"}}
translate("names of people in Lausanne", schema)
# -> "SELECT name FROM people WHERE city = 'Lausanne'"
```

The model call is injectable, which is handy for testing or for swapping in
your own client:

```python
translate("over 40", schema, complete=lambda messages: "SELECT * FROM people WHERE age > 40")
```

## Pairing with petit-db

The output is petit-db SQL, so the two go together:

```python
from ohlallm import translate
from petitdb import Database, execute

db = Database("./data")
sql = translate("people over 40, oldest first", {"people": {"name": "str", "age": "int"}})
rows = execute(db, sql)
```

## How it works

1. `render_schema` turns your `{table: {col: type}}` into a compact description.
2. `build_messages` wraps it with a system prompt that pins the model to the
   petit-db dialect and tells it to answer with SQL only.
3. `clean_sql` strips any stray markdown fences or trailing semicolons and keeps
   the first statement.

That's the whole thing. If a request doesn't fit the dialect, the model is told
to answer `-- unsupported` rather than invent something.

## Running things

```
python examples/demo.py                       # runs offline with a canned model
python -m unittest discover -s tests -v        # no network needed
```

## A few honest caveats

- It trusts the model's output. Don't point it at a database that matters
  without looking at the SQL first.
- No retries, no streaming, no schema validation of the generated SQL — petit-db
  itself will reject anything malformed.

MIT licensed.
