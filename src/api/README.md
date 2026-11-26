# API & Provider Layer (`src/api/`)

- `config.py` — Pydantic v2 settings loaded from `.env` (`LLM_PROVIDER`, model names, API keys, compiler settings).
- `llm_client.py` — Unified completion client supporting the built-in offline Antigravity engine (default), Google Gemini, Groq, Ollama, and DeepSeek.
- `deepseek.py` — Prompt-level wrappers (`generate`, `edit`, `fix`, `generate_table`) backed by `LLMClient`.
