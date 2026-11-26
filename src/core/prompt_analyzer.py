"""
Prompt Analyzer: Inspects natural language user prompts to determine the target
project architecture, optimal LaTeX report format, required domain skills,
and requested document headings before execution.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from .format_catalog import FormatCatalog, PaperFormatSpec
from .registry_manager import RegistryManager


@dataclass
class PromptAnalysis:
    raw_prompt: str
    project_type: str  # fullstack_web, api_service, ml_pipeline, mobile_android, cli_tool, research_paper
    project_name: str
    report_format: str
    report_format_name: str
    selected_skills: List[str] = field(default_factory=list)
    registry_skills: List[Dict[str, Any]] = field(default_factory=list)
    headings: List[str] = field(default_factory=list)
    include_database: bool = False
    include_api: bool = False
    include_frontend: bool = False
    include_ml: bool = False
    include_android_gradle: bool = False
    include_traffic_management: bool = False
    include_docker: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PromptAnalyzer:
    """Analyzes user prompts to pre-decide or confirm project type, format, skills, and headings."""

    PROJECT_TYPE_KEYWORDS: Dict[str, List[str]] = {
        "mobile_android": ["android", "apk", "gradle", "kotlin", "jetpack compose", "mobile app"],
        "ml_pipeline": ["ml", "machine learning", "deep learning", "neural", "pytorch", "tensorflow", "classifier", "arrhythmia", "ecg", "llm", "nlp", "training", "model"],
        "fullstack_web": ["fullstack", "full-stack", "full stack", "frontend", "react", "dashboard", "web app", "portal", "saas", "ecommerce", "e-commerce", "website"],
        "api_service": ["api", "fastapi", "rest", "microservice", "backend", "server", "service", "graphql", "endpoint"],
        "cli_tool": ["cli", "command line", "terminal tool", "typer"],
        "research_paper": ["survey", "literature review", "prisma", "paper only", "synopsis", "proposal", "lab report"],
    }

    def __init__(self, workspace_root: Optional[str] = None):
        self.registry = RegistryManager(workspace_root)

    def analyze(
        self,
        prompt: str,
        explicit_format: Optional[str] = None,
        explicit_headings: Optional[List[str]] = None,
        explicit_project_type: Optional[str] = None,
    ) -> PromptAnalysis:
        """Analyzes prompt intent and returns a structured execution plan."""
        p_lower = prompt.lower()

        # 1. Determine project type
        project_type = explicit_project_type or self._detect_project_type(p_lower)

        # 2. Determine report format
        fmt_spec: Optional[PaperFormatSpec] = None
        if explicit_format:
            fmt_spec = FormatCatalog.get_format(explicit_format)
        if not fmt_spec:
            fmt_spec = FormatCatalog.match_format_by_prompt(prompt)

        # 3. Determine capability flags & built-in skills
        include_db = any(k in p_lower for k in ["database", "db", "sql", "postgres", "sqlite", "schema", "storage", "crud"]) or project_type in {"fullstack_web", "api_service", "ml_pipeline"}
        include_api = project_type in {"fullstack_web", "api_service", "ml_pipeline"} or any(k in p_lower for k in ["api", "rest", "endpoint", "backend"])
        include_frontend = project_type == "fullstack_web" or any(k in p_lower for k in ["frontend", "ui", "dashboard", "html", "react", "web"])
        include_ml = project_type == "ml_pipeline" or any(k in p_lower for k in ["ml", "machine learning", "model", "predict", "classify", "train", "inference"])
        include_android = project_type == "mobile_android"
        include_traffic = include_api or any(k in p_lower for k in ["traffic", "rate limit", "load", "throttle", "gateway", "middleware"])

        skills: List[str] = []
        if include_db:
            skills.append("database-schema-manager")
        if include_api:
            skills.append("fastapi-rest-backend")
        if include_traffic:
            skills.append("traffic-rate-limiter-middleware")
        if include_frontend:
            skills.append("responsive-frontend-ui")
        if include_ml:
            skills.append("ml-training-inference-pipeline")
        if include_android:
            skills.append("android-gradle-kotlin-builder")
        skills.extend(["docker-deployment-packager", "ast-repo-auditor", "latex-linter-validator"])

        # 4. Match persistent registry skills
        reg_skills = self.registry.match_skills(prompt)

        # 5. Resolve headings (use explicit user headings if provided, else format defaults)
        headings = [h.strip() for h in explicit_headings if h.strip()] if explicit_headings else list(fmt_spec.default_headings)

        # 6. Derive clean project slug
        words = [w.lower() for w in prompt.split() if w.isalnum()]
        stop = {"build", "create", "make", "a", "an", "the", "with", "and", "or", "for", "in", "to", "of", "project", "app", "system"}
        filtered = [w for w in words if w not in stop]
        project_name = "-".join(filtered[:4]) if filtered else "antigravity-project"

        return PromptAnalysis(
            raw_prompt=prompt,
            project_type=project_type,
            project_name=project_name,
            report_format=fmt_spec.id,
            report_format_name=fmt_spec.name,
            selected_skills=skills,
            registry_skills=reg_skills,
            headings=headings,
            include_database=include_db,
            include_api=include_api,
            include_frontend=include_frontend,
            include_ml=include_ml,
            include_android_gradle=include_android,
            include_traffic_management=include_traffic,
            include_docker=(project_type != "research_paper"),
        )

    def _detect_project_type(self, p_lower: str) -> str:
        for ptype, kws in self.PROJECT_TYPE_KEYWORDS.items():
            if any(k in p_lower for k in kws):
                return ptype
        return "fullstack_web"
