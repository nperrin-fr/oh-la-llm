import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ohlallm import build_messages, clean_sql, render_schema, translate  # noqa: E402

SCHEMA = {"people": {"name": "str", "age": "int", "city": "str"}}


class TestRendering(unittest.TestCase):
    def test_render_schema(self):
        self.assertEqual(render_schema(SCHEMA), "people(name str, age int, city str)")

    def test_build_messages_includes_schema_and_request(self):
        msgs = build_messages("over 40", SCHEMA)
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("people(name str, age int, city str)", msgs[1]["content"])
        self.assertIn("over 40", msgs[1]["content"])

    def test_system_prompt_covers_the_dialect(self):
        system = build_messages("x", SCHEMA)[0]["content"]
        for statement in ("CREATE INDEX", "UPDATE", "COUNT(*)", "EXPLAIN", "-- unsupported"):
            self.assertIn(statement, system)


class TestCleanSql(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(clean_sql("SELECT * FROM t"), "SELECT * FROM t")

    def test_trailing_semicolon(self):
        self.assertEqual(clean_sql("SELECT * FROM t;"), "SELECT * FROM t")

    def test_markdown_fence(self):
        self.assertEqual(clean_sql("```sql\nSELECT * FROM t\n```"), "SELECT * FROM t")

    def test_fence_without_lang(self):
        self.assertEqual(clean_sql("```\nSELECT 1 FROM t\n```"), "SELECT 1 FROM t")

    def test_only_first_statement(self):
        self.assertEqual(clean_sql("SELECT 1 FROM t; DROP TABLE t"), "SELECT 1 FROM t")


class TestTranslate(unittest.TestCase):
    def test_uses_injected_completion(self):
        seen = {}

        def fake(messages):
            seen["messages"] = messages
            return "```sql\nSELECT name FROM people WHERE age > 40 ORDER BY age DESC;\n```"

        sql = translate("oldest people over 40", SCHEMA, complete=fake)
        self.assertEqual(sql, "SELECT name FROM people WHERE age > 40 ORDER BY age DESC")
        # the model was handed the schema
        self.assertIn("people(name str, age int, city str)", seen["messages"][1]["content"])

    def test_unsupported_passthrough(self):
        sql = translate("join two tables", SCHEMA, complete=lambda m: "-- unsupported")
        self.assertEqual(sql, "-- unsupported")


if __name__ == "__main__":
    unittest.main()
