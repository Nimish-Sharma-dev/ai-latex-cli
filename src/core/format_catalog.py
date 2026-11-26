"""
Format Catalog: Master catalogue of Top 20 Academic, Research, Conference,
University, and Technical Paper Formats with section-by-section structures,
submission checklists, and template mappings.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any


@dataclass
class PaperFormatSpec:
    """Specification for an academic, research, or technical document format."""
    id: str
    name: str
    category: str
    template_file: str
    description: str
    keywords: List[str]
    default_headings: List[str]
    submission_checklist: List[str] = field(default_factory=list)
    layout_notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# Built-in reference template repositories for extensible academic authoring
REFERENCE_TEMPLATE_REPOS: List[Dict[str, str]] = [
    {
        "name": "Shahriar-Labs/latex-templates",
        "url": "https://github.com/Shahriar-Labs/latex-templates",
        "coverage": "Research papers, university theses, IEEE/ACM, posters, lab reports, technical docs",
    },
    {
        "name": "enics-labs/EnICS-Templates",
        "url": "https://github.com/enics-labs/EnICS-Templates",
        "coverage": "IEEE conference & journal papers, ACM papers, MSc/PhD thesis, research proposals",
    },
    {
        "name": "thmsgo18/latex-forge-gallery",
        "url": "https://github.com/thmsgo18/latex-forge-gallery",
        "coverage": "CVPR/ICCV, arXiv, Elsevier, Springer LNCS, technical/project/internship/lab reports",
    },
    {
        "name": "Oleafly/template-packs",
        "url": "https://github.com/Oleafly/template-packs",
        "coverage": "LaTeX & Typst templates, Markdown reports, research briefs, literature reviews, posters",
    },
    {
        "name": "Swepz/LaTeX-Templates",
        "url": "https://github.com/Swepz/LaTeX-Templates",
        "coverage": "Bachelor's/Master's theses, research proposals, project plans, technical reports, slides",
    },
]


FORMAT_CATALOG: Dict[str, PaperFormatSpec] = {
    "ieee": PaperFormatSpec(
        id="ieee",
        name="IEEE Conference Research Paper",
        category="01-Research-Papers",
        template_file="ieee_paper.tex",
        description="Compact two-column IEEE conference paper for engineering, CSE, AI/ML, and networking.",
        keywords=["ieee", "conference", "embc", "tbme", "proceedings", "ieee conference"],
        default_headings=[
            "Introduction",
            "Related Work",
            "Proposed Methodology",
            "Implementation and Experimental Setup",
            "Results",
            "Discussion",
            "Conclusion",
            "Acknowledgment",
        ],
        submission_checklist=[
            "Two-column IEEEtran conference layout verified",
            "Abstract and Index Terms / Keywords populated",
            "All figures 300 DPI and referenced via \\ref{}",
            "All \\cite{} keys present in references.bib",
        ],
        layout_notes="Two-column IEEEtran conference layout.",
    ),
    "ieee_journal": PaperFormatSpec(
        id="ieee_journal",
        name="IEEE Journal / IEEE Transactions Paper",
        category="01-Research-Papers",
        template_file="ieee_journal.tex",
        description="Comprehensive journal/Transactions manuscript with theoretical foundation, comparative analysis, and author bios.",
        keywords=["ieee journal", "transactions", "ieee_journal", "journal paper", "tmi", "tpami"],
        default_headings=[
            "Introduction",
            "Literature Review",
            "Problem Formulation",
            "Proposed Method and Theoretical Foundation",
            "Experimental Methodology",
            "Results and Comparative Analysis",
            "Discussion and Limitations",
            "Conclusion and Future Research Directions",
            "Acknowledgments and Declarations",
        ],
        submission_checklist=[
            "IEEEtran journal class enabled",
            "Theoretical foundation and mathematical formulation included",
            "Data availability, funding, and conflict of interest statements included",
        ],
        layout_notes="Two-column IEEEtran journal format with extended depth.",
    ),
    "acm": PaperFormatSpec(
        id="acm",
        name="ACM Conference Paper",
        category="01-Research-Papers",
        template_file="acm_paper.tex",
        description="Official ACM SIGCONF proceedings format for CS, systems, AI, HCI, and security.",
        keywords=["acm", "sigconf", "acm conference", "chi", "neurips-acm", "ccs"],
        default_headings=[
            "Introduction",
            "Background and Related Work",
            "Problem Definition",
            "System Design and Proposed Approach",
            "Implementation",
            "Evaluation and Results",
            "Discussion and Limitations",
            "Conclusion",
            "Acknowledgments",
        ],
        submission_checklist=[
            "CCS Concepts and Keywords included",
            "Artifact availability / reproducibility notes addressed",
        ],
    ),
    "springer-lncs": PaperFormatSpec(
        id="springer-lncs",
        name="Springer LNCS Conference Paper",
        category="01-Research-Papers",
        template_file="springer-lncs.tex",
        description="Lecture Notes in Computer Science (LNCS) international conference proceedings format.",
        keywords=["springer", "lncs", "springer-lncs", "lecture notes", "miccai", "eccv"],
        default_headings=[
            "Introduction",
            "Related Work",
            "Preliminaries and Background",
            "Problem Formulation",
            "Proposed Methodology",
            "System Architecture",
            "Experimental Setup",
            "Results and Evaluation",
            "Discussion",
            "Conclusion and Future Work",
        ],
        submission_checklist=[
            "Numbered section hierarchy (1..10)",
            "LNCS author & affiliation formatting verified",
        ],
    ),
    "elsevier": PaperFormatSpec(
        id="elsevier",
        name="Elsevier Journal Research Article",
        category="01-Research-Papers",
        template_file="elsevier_journal.tex",
        description="Original research article for Elsevier engineering, science, and medical journals.",
        keywords=["elsevier", "elsarticle", "highlights", "graphical abstract"],
        default_headings=[
            "Highlights",
            "Introduction",
            "Materials and Methods",
            "Results",
            "Discussion",
            "Conclusion",
            "Author Contributions and Funding",
            "Declaration of Competing Interest",
            "Data Availability Statement",
        ],
        submission_checklist=[
            "Highlights and Keywords included",
            "CRediT author contributions and competing interest declarations present",
        ],
    ),
    "springer_nature": PaperFormatSpec(
        id="springer_nature",
        name="Springer Nature Journal Article",
        category="01-Research-Papers",
        template_file="springer_nature.tex",
        description="Scientific and technical journal format for Springer Nature publications.",
        keywords=["springer nature", "springer_nature", "sn-jnl", "nature"],
        default_headings=[
            "Introduction",
            "Methods",
            "Results",
            "Discussion",
            "Conclusion and Study Limitations",
            "Data and Code Availability",
            "Author Contributions and Ethics",
        ],
        submission_checklist=[
            "Data Availability and Code Availability statements included",
            "Ethics approval / competing interests addressed",
        ],
    ),
    "arxiv": PaperFormatSpec(
        id="arxiv",
        name="arXiv Preprint Paper",
        category="01-Research-Papers",
        template_file="arxiv_preprint.tex",
        description="Clean single/two-column preprint format for early research dissemination on arXiv.",
        keywords=["arxiv", "preprint", "cs.lg", "cs.se", "cs.ai"],
        default_headings=[
            "Introduction",
            "Related Work and Background",
            "Proposed Method",
            "Experimental Setup",
            "Results",
            "Discussion and Limitations",
            "Conclusion",
            "Appendices",
        ],
        submission_checklist=[
            "Self-contained LaTeX source with embedded or bundled .bib",
            "No external broken image paths",
        ],
    ),
    "imrad": PaperFormatSpec(
        id="imrad",
        name="Standard IMRaD Research Paper",
        category="02-Literature-Reviews",
        template_file="imrad_paper.tex",
        description="Universal Introduction, Methods, Results, and Discussion scientific paper structure.",
        keywords=["imrad", "scientific paper", "empirical study", "standard"],
        default_headings=[
            "Introduction",
            "Methods",
            "Results",
            "Discussion",
            "Conclusion",
        ],
        submission_checklist=[
            "Research questions & hypothesis stated in Introduction",
            "Statistical analysis and procedures detailed in Methods",
        ],
    ),
    "prisma": PaperFormatSpec(
        id="prisma",
        name="Systematic Literature Review (PRISMA)",
        category="02-Literature-Reviews",
        template_file="prisma_review.tex",
        description="PRISMA 2020 systematic literature review with eligibility criteria, screening, and risk of bias.",
        keywords=["prisma", "systematic review", "systematic literature", "meta-analysis"],
        default_headings=[
            "Introduction",
            "Methods and Review Protocol",
            "Search Strategy and Selection Process",
            "Results and Study Identification",
            "Quality and Risk of Bias Assessment",
            "Discussion",
            "Conclusion and PRISMA Checklist",
        ],
        submission_checklist=[
            "Eligibility criteria and information sources documented",
            "PRISMA flow counts and included study characteristics tabulated",
        ],
    ),
    "survey": PaperFormatSpec(
        id="survey",
        name="Review / Survey Research Paper",
        category="02-Literature-Reviews",
        template_file="survey_paper.tex",
        description="Comprehensive survey paper comparing existing approaches, datasets, and open challenges.",
        keywords=["survey", "review paper", "literature survey", "taxonomy", "state of the art"],
        default_headings=[
            "Introduction and Scope of Review",
            "Background and Fundamentals",
            "Classification of Existing Approaches",
            "Literature Review and Comparative Analysis",
            "Datasets and Performance Benchmarks",
            "Research Gaps and Open Challenges",
            "Future Research Directions and Conclusion",
        ],
        submission_checklist=[
            "Comparative taxonomy table across surveyed methods",
            "Research gaps and open challenges clearly enumerated",
        ],
    ),
    "report": PaperFormatSpec(
        id="report",
        name="VTU / University Major Project Report",
        category="03-University-Reports",
        template_file="project_report.tex",
        description="Comprehensive university engineering project report with preliminary pages and 8 chapters.",
        keywords=["vtu", "project report", "university report", "b.e.", "b.tech", "capstone", "major project"],
        default_headings=[
            "Introduction",
            "Literature Survey",
            "System Analysis",
            "System Design",
            "Methodology",
            "Implementation",
            "Testing and Results",
            "Conclusion and Future Scope",
        ],
        submission_checklist=[
            "Cover page, Certificate, Declaration, TOC, LOF, LOT included",
            "Chapters 1-8 complete with zero placeholders",
        ],
    ),
    "thesis": PaperFormatSpec(
        id="thesis",
        name="Undergraduate / Master's Thesis or Dissertation",
        category="03-University-Reports",
        template_file="thesis.tex",
        description="Multi-chapter B.E./M.Tech/MS/PhD thesis with front matter, 10 chapters, and appendices.",
        keywords=["thesis", "dissertation", "mtech", "phd", "masters"],
        default_headings=[
            "Introduction",
            "Literature Review",
            "Theoretical Background",
            "Research Methodology",
            "System and Experimental Design",
            "Implementation and Data Collection",
            "Results",
            "Analysis and Discussion",
            "Conclusion",
            "Future Work",
        ],
        submission_checklist=[
            "Front matter (Title, Declaration, Acknowledgments, TOC, LOF, LOT)",
            "10 structured chapters and end-matter appendices",
        ],
    ),
    "proposal": PaperFormatSpec(
        id="proposal",
        name="Research Proposal / Project Proposal",
        category="03-University-Reports",
        template_file="research_proposal.tex",
        description="Grant/thesis proposal covering problem statement, methodology, timeline, budget, and risk.",
        keywords=["proposal", "research proposal", "project proposal", "grant", "synopsis"],
        default_headings=[
            "Introduction and Problem Statement",
            "Research Questions and Objectives",
            "Literature Review",
            "Proposed Methodology",
            "Expected Results and Contributions",
            "Feasibility, Timeline, and Budget",
            "Risk Assessment and Ethical Considerations",
        ],
        submission_checklist=[
            "Clear research questions, hypothesis, and timeline",
            "Budget estimation and risk mitigation table included",
        ],
    ),
    "technical_report": PaperFormatSpec(
        id="technical_report",
        name="Technical Report / Engineering Report",
        category="04-Technical-Documentation",
        template_file="technical_report.tex",
        description="Engineering investigation and system evaluation report with requirements, cost, and risk.",
        keywords=["technical report", "engineering report", "whitepaper", "evaluation report"],
        default_headings=[
            "Executive Summary",
            "Introduction and Scope",
            "Technical Requirements and Problem Analysis",
            "Proposed Solution and Architecture",
            "Implementation Details",
            "Testing, Validation, and Performance",
            "Cost Analysis, Risks, and Recommendations",
            "Conclusion",
        ],
        submission_checklist=[
            "Document control info and executive summary present",
            "Performance evaluation and recommendations included",
        ],
    ),
    "lab_report": PaperFormatSpec(
        id="lab_report",
        name="Laboratory / Experimental Research Report",
        category="03-University-Reports",
        template_file="lab_report.tex",
        description="Structured lab experiment report with apparatus, theory, observations, error analysis, and viva.",
        keywords=["lab report", "laboratory", "experiment", "practical", "viva"],
        default_headings=[
            "Aim and Apparatus Required",
            "Theory and Relevant Formulae",
            "Experimental Setup and Procedure",
            "Observations and Calculations",
            "Results and Error Analysis",
            "Discussion and Precautions",
            "Conclusion and Viva Questions",
        ],
        submission_checklist=[
            "Observation tables and calculations included",
            "Sources of error and precautions documented",
        ],
    ),
    "case_study": PaperFormatSpec(
        id="case_study",
        name="Case Study / Industrial Research Report",
        category="04-Technical-Documentation",
        template_file="case_study.tex",
        description="Industrial case study analyzing organizational context, root causes, alternatives, and impact.",
        keywords=["case study", "industrial", "root cause", "postmortem", "deployment study"],
        default_headings=[
            "Executive Summary",
            "Introduction and Case Context",
            "Problem Identification and Objectives",
            "Methodology and Data Collection",
            "Situation and Root Cause Analysis",
            "Proposed Solutions and Alternatives",
            "Implementation Plan and Impact",
            "Limitations and Conclusion",
        ],
        submission_checklist=[
            "Root cause analysis and evaluation of alternatives included",
        ],
    ),
    "github_docs": PaperFormatSpec(
        id="github_docs",
        name="GitHub Project Documentation / Research Repository",
        category="04-Technical-Documentation",
        template_file="github_docs.tex",
        description="Reproducible software/research repository documentation covering setup, API, datasets, and benchmarks.",
        keywords=["github", "readme", "repository docs", "reproducibility", "open source"],
        default_headings=[
            "Project Overview and Objectives",
            "System Architecture and Tech Stack",
            "Installation and Configuration",
            "API Documentation and Usage",
            "Dataset and Reproducibility Details",
            "Testing and Performance Benchmarks",
            "Limitations, Roadmap, and Citation",
        ],
        submission_checklist=[
            "Prerequisites, installation, env vars, and test instructions documented",
            "Citation and license metadata included",
        ],
    ),
    "software_design": PaperFormatSpec(
        id="software_design",
        name="Software Engineering / System Design Report",
        category="04-Technical-Documentation",
        template_file="software_design.tex",
        description="Full SDLC architecture report covering HLD/LLD, UML, database schema, API design, and security.",
        keywords=["software design", "system design", "hld", "lld", "uml", "srs", "sdd"],
        default_headings=[
            "Executive Summary and Scope",
            "Stakeholder and Requirements Analysis",
            "System Architecture (HLD and LLD)",
            "Database Schema and API Design",
            "Implementation and Security Architecture",
            "Testing Strategy and Test Cases",
            "Deployment, Scalability, and Maintenance",
            "Conclusion",
        ],
        submission_checklist=[
            "Functional & non-functional requirements tabulated",
            "Database schema, API endpoints, and security architecture documented",
        ],
    ),
    "poster": PaperFormatSpec(
        id="poster",
        name="Academic Poster / Extended Abstract",
        category="05-Conference-Submissions",
        template_file="poster.tex",
        description="Conference poster and extended abstract format with visual highlights and QR/demo links.",
        keywords=["poster", "extended abstract", "exhibition", "symposium"],
        default_headings=[
            "Introduction and Problem Statement",
            "Research Objectives",
            "Methodology and Architecture",
            "Results and Visualizations",
            "Discussion and Future Scope",
            "References and Acknowledgments",
        ],
        submission_checklist=[
            "Concise high-impact visual layout",
            "QR/repository reference included",
        ],
    ),
    "presentation": PaperFormatSpec(
        id="presentation",
        name="Conference Presentation Slides (Beamer)",
        category="05-Conference-Submissions",
        template_file="presentation.tex",
        description="16:9 widescreen Beamer presentation deck for conference talks and thesis defenses.",
        keywords=["presentation", "slides", "beamer", "deck", "talk", "defense"],
        default_headings=[
            "Research Background and Motivation",
            "Problem Statement and Gap",
            "Proposed Approach and Architecture",
            "Implementation and Setup",
            "Results and Comparative Analysis",
            "Conclusion and Future Scope",
        ],
        submission_checklist=[
            "16:9 Beamer aspect ratio",
            "Clean slide density with figures and tables",
        ],
    ),
    "video_article": PaperFormatSpec(
        id="video_article",
        name="Video Research Paper / Video Article",
        category="05-Conference-Submissions",
        template_file="video_article.tex",
        description="Multimedia research manuscript accompanying a recorded video demonstration and transcript.",
        keywords=["video", "video article", "video paper", "multimedia", "demo paper", "video format"],
        default_headings=[
            "Introduction and Research Problem",
            "Methodology and Experimental Setup",
            "Equipment and Materials",
            "Video Demonstration Description and Script",
            "Results and Discussion",
            "Conclusion and Supplementary Video Links",
        ],
        submission_checklist=[
            "Written manuscript + video script/storyboard",
            "Supplementary video link, transcript, and captions checklist",
        ],
    ),
}


class FormatCatalog:
    """Provides discovery, prompt matching, and metadata lookup across all 20+ formats."""

    @staticmethod
    def list_formats() -> List[PaperFormatSpec]:
        return list(FORMAT_CATALOG.values())

    @staticmethod
    def get_format(format_id: str) -> Optional[PaperFormatSpec]:
        key = format_id.lower().strip().replace(" ", "_")
        aliases = {
            "ieee_conference": "ieee",
            "ieee_conf": "ieee",
            "acm_conference": "acm",
            "lncs": "springer-lncs",
            "springer_lncs": "springer-lncs",
            "elsevier_journal": "elsevier",
            "arxiv_preprint": "arxiv",
            "prisma_review": "prisma",
            "survey_paper": "survey",
            "review": "survey",
            "vtu": "report",
            "vtu_report": "report",
            "project_report": "report",
            "dissertation": "thesis",
            "research_proposal": "proposal",
            "extended_abstract": "poster",
            "slides": "presentation",
            "video": "video_article",
            "video_paper": "video_article",
        }
        resolved = aliases.get(key, key)
        return FORMAT_CATALOG.get(resolved)

    @staticmethod
    def match_format_by_prompt(prompt: str) -> PaperFormatSpec:
        p = prompt.lower()
        # Check multi-word specific matches first
        priority_checks = [
            ("video_article", ["video article", "video paper", "video format", "video research"]),
            ("ieee_journal", ["ieee journal", "transactions", "ieee transactions"]),
            ("prisma", ["prisma", "systematic review", "systematic literature"]),
            ("survey", ["survey", "literature review", "review paper"]),
            ("springer-lncs", ["springer lncs", "lncs", "lecture notes"]),
            ("springer_nature", ["springer nature", "nature"]),
            ("elsevier", ["elsevier", "elsarticle"]),
            ("arxiv", ["arxiv", "preprint"]),
            ("imrad", ["imrad"]),
            ("proposal", ["proposal", "synopsis", "grant"]),
            ("lab_report", ["lab report", "laboratory", "experiment report"]),
            ("case_study", ["case study", "industrial research"]),
            ("software_design", ["software design", "system design", "hld", "lld", "srs"]),
            ("github_docs", ["github doc", "repository doc", "readme"]),
            ("technical_report", ["technical report", "engineering report", "whitepaper"]),
            ("poster", ["poster", "extended abstract"]),
            ("presentation", ["presentation", "slides", "beamer", "deck", "talk"]),
            ("thesis", ["thesis", "dissertation", "phd", "mtech"]),
            ("acm", ["acm", "sigconf"]),
            ("report", ["vtu", "major project", "project report", "capstone"]),
            ("ieee", ["ieee", "conference"]),
        ]
        for fmt_id, kws in priority_checks:
            if any(k in p for k in kws):
                return FORMAT_CATALOG[fmt_id]
        return FORMAT_CATALOG["ieee"]

    @staticmethod
    def get_reference_repos() -> List[Dict[str, str]]:
        return REFERENCE_TEMPLATE_REPOS
