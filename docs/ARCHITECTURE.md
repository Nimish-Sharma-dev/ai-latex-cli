# System Architecture

The AI LaTeX & Project Harness is organized into four decoupled layers:

```text
IDE / Agent (Cursor, Antigravity, MCP Client)
    |
    v  (JSON-RPC 2.0 stdio or Python SDK)
src/harness/
  ├── mcp_server.py       # Pure-Python MCP stdio server (14 tools)
  ├── engine.py           # AntigravityHarness programmatic SDK
  └── installer.py        # Workspace config generator (.cursor/, .agent/)
    |
    v
src/core/
  ├── prompt_analyzer.py  # Project type, format, skill & heading detection
  ├── format_catalog.py   # 21 academic, research, university & technical formats
  ├── project_coder.py    # Deployable repo builder (DB, API, ML, UI, Android, Docker)
  ├── git_manager.py      # Staged multi-commit Git history manager
  ├── repo_auditor.py     # AST symbol, dependency & LOC auditor
  ├── complexity_analyzer.py # Cyclomatic, Cognitive, Halstead, MI, duplication
  ├── dependency_scanner.py  # Multi-ecosystem manifests, licenses, CVEs, SBOM
  ├── report_generator.py # Zero-placeholder LaTeX report synthesizer
  ├── incremental_updater.py # Phase-based report & references.bib updater
  ├── figure_generator.py # 300 DPI architecture, benchmark & terminal PNGs
  ├── citation_manager.py # Verified BibTeX & embedded bibliography builder
  ├── latex_linter.py     # 15+ static LaTeX validation rules
  ├── markdown_converter.py # Pure-Python Markdown-to-LaTeX converter
  ├── template_engine.py  # Pure-Python inheritance & filter template engine
  ├── export_manager.py   # HTML5, DOCX, plain text, Overleaf ZIP, tar.gz, manifest
  ├── compiler.py         # pdflatex / xelatex / latexmk wrapper & log parser
  ├── fs_manager.py       # Safe file I/O, backups & template loading
  └── registry_manager.py # Persistent .latex_ai/registry.json store
    |
    v
src/api/
  ├── config.py           # Pydantic settings (.env)
  ├── llm_client.py       # Antigravity offline engine + Gemini, Groq, Ollama, DeepSeek
  └── deepseek.py         # Unified prompt wrappers
```

## Key Data Flows

1. **Prompt-to-Project Flow**: `analyze_prompt` classifies the prompt into a `PromptAnalysis` plan -> `build_project` scaffolds the deployable repository and creates staged Git commits -> `generate_report` audits the generated codebase and synthesizes the LaTeX manuscript, 300 DPI figures, and `references.bib`.
2. **Incremental Phase Flow**: After each research, literature survey, implementation, or testing phase, `update_report_phase` appends phase findings into the target LaTeX section, updates `references.bib`, and persists progress in `.report_state.json`.
3. **Quality & Export Flow**: `lint_latex`, `analyze_complexity`, and `scan_dependencies` validate code and LaTeX quality before `export_project` packages the output for Overleaf, HTML5, DOCX, or archival distribution.
