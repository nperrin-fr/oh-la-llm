"""oh-la-llm — plain language in, petit-db SQL out, via any OpenAI-compatible API."""

from .client import LLMError, chat
from .translate import build_messages, clean_sql, render_schema, translate

__all__ = [
    "translate", "build_messages", "clean_sql", "render_schema",
    "chat", "LLMError",
]
__version__ = "0.1.0"
