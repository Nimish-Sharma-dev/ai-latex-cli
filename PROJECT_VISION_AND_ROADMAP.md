# Project Vision & Architecture Roadmap

## Problem Statement

Engineering teams and researchers spend disproportionate time on boilerplate setup, LaTeX formatting, bibliography management, and keeping documentation synchronized with evolving codebases.

## Core Design Philosophy

1. **IDE-Native Harness First**: Expose capabilities as a pure-Python stdio MCP server (`ai-latex-harness`) and Python SDK (`AntigravityHarness`) so Cursor, Antigravity, and other IDEs can invoke them directly.
2. **Offline-First Intelligence**: Operate out of the box with the built-in Antigravity synthesis engine, with optional free-tier or local LLM backends (Gemini, Groq, Ollama, DeepSeek).
3. **Separate Content from Format**: Support 20+ standardized academic, research, conference, university, and technical formats via `FormatCatalog` and `TemplateEngine`, while allowing custom heading selection and incremental phase updates.
4. **End-to-End Deployable Output**: Scaffold complete repositories (SQL schemas, FastAPI + rate-limiting middleware, ML pipelines, frontend UI, Android Gradle builds, Docker, tests, and staged Git commits) alongside verified LaTeX reports.

## Completed Milestones

- **Phase 1 — Core Engines & AST Auditor**: `RepoAuditor`, `FigureGenerator`, `CitationManager`, `LaTeXCompiler`, `FileSystemManager`.
- **Phase 2 — Persistent Registry**: `RegistryManager` storing skills, harnesses, and custom LaTeX formats in `.latex_ai/registry.json`.
- **Phase 3 — Production Analysis & Export**: `MarkdownConverter`, `DependencyScanner`, `ComplexityAnalyzer`, `LaTeXLinter`, `TemplateEngine`, `ExportManager`.
- **Phase 4 — Format Catalog & Incremental Builder**: `FormatCatalog` (21 formats), `PromptAnalyzer`, `GitManager` (multi-commit), `IncrementalReportUpdater`, and upgraded `ProjectCoder`.
- **Phase 5 — IDE Harness & MCP Server**: `AntigravityHarness`, pure-Python stdio `MCPServer`, and `install_ide_harness` for Cursor and Antigravity.
