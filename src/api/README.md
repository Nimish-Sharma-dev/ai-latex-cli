# `src/api/` — Multi-Provider LLM Intelligence Layer

This package contains the multi-provider artificial intelligence engine that powers the **AI LaTeX CLI (`latex-ai`)**. It translates user prompts, codebase static audit data, and compilation error diagnostics into structured, compilation-ready LaTeX manuscripts and clean Python code.

---

## 🏗️ Architecture & Module Breakdown

```text
src/api/
├── config.py       # Configuration settings, provider selection, and API credentials
├── llm_client.py   # Multi-provider unified LLM client with retry logic and prompt builders
├── deepseek.py     # Backward-compatible functional interface and specialized LaTeX prompts
└── __init__.py     # Package exports
```

---

## 🔌 Supported AI Providers

The system is architected for **zero credit lock-in**. Users can run completely offline with no API keys, use free-tier cloud endpoints, or connect private local models:

| Provider | Configuration Key | Default Model | Pricing & Quota | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity Engine** *(Default)* | `DEFAULT_LLM_PROVIDER=antigravity` | Built-in Engine | **100% Free** (No API Key Required) | Offline generation, zero-setup onboarding, air-gapped systems |
| **Google Gemini** | `GEMINI_API_KEY` | `gemini-1.5-flash` | **Free Tier** (15 RPM / 1M TPM) | Long context codebase analysis, rapid LaTeX synthesis |
| **Groq Cloud** | `GROQ_API_KEY` | `llama-3.3-70b-versatile` | **Free Tier** (30 RPM / 100k TPD) | Ultra-low latency code generation and table synthesis |
| **Ollama (Local)** | `OLLAMA_BASE_URL` | `llama3.2` | **100% Free** (Local Hardware) | Completely private, local workstation execution |
| **DeepSeek API** | `DEEPSEEK_API_KEY` | `deepseek-chat` | Commercial Pay-per-token | Deep mathematical reasoning and intricate proofs |

---

## ⚙️ Configuration & Environment Setup

All provider credentials are automatically resolved from your local `.env` file (or system environment variables) via `src/api/config.py`:

```ini
# .env Configuration Example

# Choose active default provider: antigravity, gemini, groq, ollama, or deepseek
DEFAULT_LLM_PROVIDER=antigravity

# Google Gemini API
GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-1.5-flash

# Groq Cloud API
GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile

# Local Ollama Endpoint
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# DeepSeek API (OpenAI-compatible)
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

Check your active provider status in the terminal anytime:
```bash
latex-ai config
```

---

## 🧩 Module Details

### 1. `src/api/llm_client.py` (`LLMClient`)
The core interface bridging high-level document synthesis commands with AI endpoints:
- **`generate_completion(prompt, system_prompt, max_tokens, temperature)`:** Dispatches requests to the active provider with exponential backoff and timeout handling.
- **`clean_latex_output(raw_text)`:** Strips conversational filler, preamble explanations, and enclosing markdown code fences (` ```latex ... ``` `), returning pure, compilable LaTeX code.
- **`parse_json_response(raw_text)`:** Extracts structured JSON dictionaries from model responses for intent detection in `latex-ai learn` and code plan generation in `latex-ai build`.

### 2. `src/api/deepseek.py`
Provides backward compatibility with the original DeepSeek wrapper and hosts domain-tuned prompt templates:
- **`call_llm(prompt, template)`:** Fills base LaTeX template placeholders using structured prompts.
- **`generate(prompt)`:** Generates raw document bodies without templates.
- **`edit(latex_code, prompt, section_name)`:** Surgically edits a specific section or the entire document.
- **`fix(latex_code, error_log)`:** Analyzes compiler log errors and outputs an auto-repaired `.tex` string.
- **`generate_table(prompt, caption)`:** Generates standalone `booktabs` LaTeX tables with aligned columns.

### 3. `src/api/config.py`
Uses `pydantic-settings` to manage strongly-typed application configuration:
- Auto-detects available API keys.
- Fallback sequence: Antigravity → Gemini → Groq → Ollama → DeepSeek.
- Validates model temperature and token limits to ensure deterministic LaTeX syntax.
