"""
Dependency Scanner & Security Auditor: Performs deep dependency analysis across
multiple ecosystems, detects licenses, checks for known vulnerabilities using
offline heuristics, builds dependency graphs, and generates SPDX-lite SBOMs.
"""

import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class DependencyScanner:
    """Scans a repository for dependency manifests across seven ecosystems,
    detects the project license, flags known-vulnerable packages, identifies
    unconstrained version specifiers, and can emit an SPDX-lite SBOM."""

    # ── ecosystem manifest filenames ──────────────────────────────────────
    _MANIFEST_PATTERNS: Dict[str, str] = {
        "requirements.txt": "python",
        "setup.py": "python",
        "pyproject.toml": "python",
        "package.json": "node",
        "package-lock.json": "node",
        "Cargo.toml": "rust",
        "go.mod": "go",
        "pom.xml": "java",
        "Gemfile": "ruby",
        # .csproj handled separately via extension match
    }

    _IGNORED_DIRS = {
        ".git", ".svn", ".hg", "node_modules", "venv", ".venv", "env",
        "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "dist", "build", "target", ".next", ".nuxt", "coverage",
        ".idea", ".vscode", ".tox", "egg-info",
    }

    # ── known vulnerable packages (offline heuristic DB) ──────────────────
    # Format: (ecosystem, package_name_lower) -> list of
    #   {"below": version_tuple, "severity": str, "advisory": str}
    _VULN_DB: Dict[Tuple[str, str], List[Dict[str, Any]]] = {
        # Python
        ("python", "requests"): [
            {"below": (2, 20, 0), "severity": "high",
             "advisory": "CVE-2018-18074 — HTTP credentials leak on redirect"},
        ],
        ("python", "urllib3"): [
            {"below": (1, 24, 2), "severity": "high",
             "advisory": "CVE-2018-20060 — CRLF injection via host header"},
        ],
        ("python", "flask"): [
            {"below": (0, 12, 3), "severity": "medium",
             "advisory": "CVE-2018-1000656 — Denial of service via JSON"},
        ],
        ("python", "django"): [
            {"below": (3, 2, 15), "severity": "high",
             "advisory": "CVE-2022-28346 — SQL injection in QuerySet.annotate"},
        ],
        ("python", "pyyaml"): [
            {"below": (5, 4, 0), "severity": "critical",
             "advisory": "CVE-2020-1747 — Arbitrary code execution via FullLoader"},
        ],
        ("python", "jinja2"): [
            {"below": (2, 11, 3), "severity": "high",
             "advisory": "CVE-2019-10906 — Sandbox escape"},
        ],
        ("python", "pillow"): [
            {"below": (8, 3, 2), "severity": "high",
             "advisory": "CVE-2022-22817 — Arbitrary expression evaluation in PIL.ImageMath"},
        ],
        ("python", "cryptography"): [
            {"below": (3, 3, 2), "severity": "high",
             "advisory": "CVE-2020-36242 — Symmetric-key buffer over-read"},
        ],
        ("python", "numpy"): [
            {"below": (1, 22, 0), "severity": "medium",
             "advisory": "CVE-2021-41496 — Buffer overflow in array_from_pyobj"},
        ],
        ("python", "setuptools"): [
            {"below": (65, 5, 1), "severity": "medium",
             "advisory": "CVE-2022-40897 — ReDoS in package_index"},
        ],
        # Node.js
        ("node", "lodash"): [
            {"below": (4, 17, 21), "severity": "critical",
             "advisory": "CVE-2021-23337 — Command injection via template"},
        ],
        ("node", "minimist"): [
            {"below": (1, 2, 6), "severity": "critical",
             "advisory": "CVE-2021-44906 — Prototype pollution"},
        ],
        ("node", "node-fetch"): [
            {"below": (2, 6, 7), "severity": "high",
             "advisory": "CVE-2022-0235 — Credential exposure on redirect"},
        ],
        ("node", "express"): [
            {"below": (4, 17, 3), "severity": "medium",
             "advisory": "CVE-2022-24999 — Prototype pollution via qs"},
        ],
        ("node", "axios"): [
            {"below": (0, 21, 2), "severity": "high",
             "advisory": "CVE-2021-3749 — ReDoS in trim function"},
        ],
        ("node", "tar"): [
            {"below": (6, 1, 9), "severity": "high",
             "advisory": "CVE-2021-37701 — Arbitrary file overwrite"},
        ],
        ("node", "glob-parent"): [
            {"below": (5, 1, 2), "severity": "high",
             "advisory": "CVE-2020-28469 — Regular expression DoS"},
        ],
        ("node", "json5"): [
            {"below": (2, 2, 2), "severity": "high",
             "advisory": "CVE-2022-46175 — Prototype pollution"},
        ],
        ("node", "semver"): [
            {"below": (7, 5, 2), "severity": "medium",
             "advisory": "CVE-2022-25883 — ReDoS"},
        ],
        ("node", "jsonwebtoken"): [
            {"below": (9, 0, 0), "severity": "high",
             "advisory": "CVE-2022-23529 — Arbitrary code execution via secretOrPublicKey"},
        ],
    }

    # ── license fingerprints ──────────────────────────────────────────────
    _LICENSE_SIGNATURES: List[Tuple[str, str, str]] = [
        # (spdx_id, fingerprint_phrase, confidence)
        ("MIT", "permission is hereby granted, free of charge", "high"),
        ("Apache-2.0", "apache license", "high"),
        ("GPL-3.0", "gnu general public license", "high"),
        ("GPL-2.0", "gnu general public license.*version 2", "medium"),
        ("LGPL-3.0", "gnu lesser general public license", "high"),
        ("LGPL-2.1", "gnu library general public license", "medium"),
        ("BSD-3-Clause", "redistribution and use in source and binary forms", "medium"),
        ("BSD-2-Clause", "redistribution and use in source and binary forms", "medium"),
        ("ISC", "permission to use, copy, modify", "medium"),
        ("MPL-2.0", "mozilla public license", "high"),
        ("Unlicense", "this is free and unencumbered software", "high"),
        ("Proprietary", "all rights reserved", "low"),
    ]

    _LICENSE_FILENAMES = [
        "LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "LICENCE.md",
        "LICENCE.txt", "COPYING", "COPYING.md", "COPYING.txt",
    ]

    def __init__(self) -> None:
        """Initialise scanner (stateless — all state derived per scan)."""

    # ══════════════════════════════════════════════════════════════════════
    #  Public API
    # ══════════════════════════════════════════════════════════════════════

    def scan(self, repo_path: str | Path) -> Dict[str, Any]:
        """Perform a full dependency & security scan of *repo_path*.

        Returns a dict with keys:
            manifests_found, total_dependencies, dependencies_by_ecosystem,
            dependency_graph, license, vulnerabilities,
            unconstrained_versions, summary
        """
        root = Path(repo_path).resolve()
        if not root.is_dir():
            return self._empty_result(f"Path does not exist or is not a directory: {root}")

        manifests_found: List[str] = []
        dependency_graph: Dict[str, List[Dict[str, str]]] = {}
        all_deps: List[Dict[str, str]] = []

        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in self._IGNORED_DIRS and not d.startswith(".")]

            for fname in filenames:
                full_path = Path(dirpath) / fname
                rel_path = str(full_path.relative_to(root))

                # Match manifest by exact name
                eco = self._MANIFEST_PATTERNS.get(fname)
                # Match .csproj by extension
                if eco is None and fname.lower().endswith(".csproj"):
                    eco = "dotnet"

                if eco is None:
                    continue

                deps = self._parse_manifest(full_path, fname, eco)
                if deps is not None:
                    manifests_found.append(rel_path)
                    dependency_graph[rel_path] = deps
                    all_deps.extend(deps)

        # De-duplicate by (name, ecosystem)
        seen_keys: set = set()
        deduped: List[Dict[str, str]] = []
        for dep in all_deps:
            key = (dep["name"].lower(), dep["ecosystem"])
            if key not in seen_keys:
                seen_keys.add(key)
                deduped.append(dep)

        # Group by ecosystem
        deps_by_eco: Dict[str, List[str]] = {}
        for dep in deduped:
            deps_by_eco.setdefault(dep["ecosystem"], []).append(dep["name"])

        # License detection
        license_info = self._detect_license(root)

        # Vulnerability check
        vulns = self._check_vulnerabilities(deduped)

        # Unconstrained versions
        unconstrained = [
            dep["name"] for dep in deduped
            if not dep["version_spec"] or dep["version_spec"] == "*"
        ]

        # Summary
        summary_parts = [
            f"Found {len(manifests_found)} manifest(s) across {len(deps_by_eco)} ecosystem(s) "
            f"with {len(deduped)} unique dependencies.",
        ]
        if vulns:
            summary_parts.append(f"⚠ {len(vulns)} known vulnerability/ies flagged.")
        if unconstrained:
            summary_parts.append(
                f"ℹ {len(unconstrained)} dependency/ies have no version constraint."
            )
        if license_info["type"]:
            summary_parts.append(f"License detected: {license_info['type']} ({license_info['confidence']} confidence).")
        else:
            summary_parts.append("No license file detected.")

        return {
            "manifests_found": manifests_found,
            "total_dependencies": len(deduped),
            "dependencies_by_ecosystem": deps_by_eco,
            "dependency_graph": dependency_graph,
            "license": license_info,
            "vulnerabilities": vulns,
            "unconstrained_versions": unconstrained,
            "summary": " ".join(summary_parts),
        }

    def generate_sbom(self, repo_path: str | Path) -> str:
        """Return an SPDX-lite Software Bill of Materials as a formatted string.

        Runs a scan internally then formats the dependency list into the
        SPDX tag-value minimal profile.
        """
        root = Path(repo_path).resolve()
        scan_data = self.scan(root)

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        project_name = root.name

        lines: List[str] = [
            "SPDXVersion: SPDX-2.3",
            "DataLicense: CC0-1.0",
            f"SPDXID: SPDXRef-DOCUMENT",
            f"DocumentName: {project_name}-sbom",
            f"DocumentNamespace: https://spdx.org/spdxdocs/{project_name}-{now}",
            f"Creator: Tool: ai-latex-cli-dependency-scanner",
            f"Created: {now}",
            "",
            "##### Package: Root Project",
            f"PackageName: {project_name}",
            f"SPDXID: SPDXRef-RootPackage",
            "PackageDownloadLocation: NOASSERTION",
            "FilesAnalyzed: false",
        ]

        lic = scan_data["license"]
        if lic["type"]:
            lines.append(f"PackageLicenseConcluded: {lic['type']}")
        else:
            lines.append("PackageLicenseConcluded: NOASSERTION")
        lines.append("PackageLicenseDeclared: NOASSERTION")
        lines.append("PackageCopyrightText: NOASSERTION")
        lines.append("")

        # Individual dependency packages
        for idx, dep in enumerate(self._all_deduped_from_graph(scan_data["dependency_graph"]), start=1):
            spdx_id = f"SPDXRef-Dependency-{idx}"
            version_info = dep["version_spec"] if dep["version_spec"] else "NOASSERTION"
            lines.extend([
                f"##### Dependency #{idx}",
                f"PackageName: {dep['name']}",
                f"SPDXID: {spdx_id}",
                f"PackageVersion: {version_info}",
                "PackageDownloadLocation: NOASSERTION",
                "FilesAnalyzed: false",
                "PackageLicenseConcluded: NOASSERTION",
                "PackageLicenseDeclared: NOASSERTION",
                "PackageCopyrightText: NOASSERTION",
                f"ExternalRef: PACKAGE-MANAGER {dep['ecosystem']}",
                f"Relationship: SPDXRef-RootPackage DEPENDS_ON {spdx_id}",
                "",
            ])

        return "\n".join(lines)

    # ══════════════════════════════════════════════════════════════════════
    #  Manifest parsers — one per ecosystem
    # ══════════════════════════════════════════════════════════════════════

    def _parse_manifest(
        self, path: Path, fname: str, ecosystem: str
    ) -> Optional[List[Dict[str, str]]]:
        """Dispatch to the right parser; return None on unrecoverable error."""
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None

        dispatch = {
            "requirements.txt": self._parse_requirements_txt,
            "setup.py": self._parse_setup_py,
            "pyproject.toml": self._parse_pyproject_toml,
            "package.json": self._parse_package_json,
            "package-lock.json": self._parse_package_lock_json,
            "Cargo.toml": self._parse_cargo_toml,
            "go.mod": self._parse_go_mod,
            "pom.xml": self._parse_pom_xml,
            "Gemfile": self._parse_gemfile,
        }

        if fname.lower().endswith(".csproj"):
            return self._parse_csproj(text, ecosystem)

        parser = dispatch.get(fname)
        if parser:
            return parser(text, ecosystem)
        return None

    # ── Python ────────────────────────────────────────────────────────────

    def _parse_requirements_txt(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``requirements.txt`` (PEP 508 simplified)."""
        deps: List[Dict[str, str]] = []
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue
            # Remove environment markers after ;
            line = line.split(";")[0].strip()
            # Remove extras like [security]
            line = re.sub(r"\[.*?\]", "", line)
            match = re.match(r"^([A-Za-z0-9_.\-]+)\s*(.*)", line)
            if match:
                name = match.group(1).strip()
                version_spec = match.group(2).strip()
                deps.append(self._dep(name, version_spec, eco))
        return deps

    def _parse_setup_py(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Extract ``install_requires`` strings from setup.py via regex."""
        deps: List[Dict[str, str]] = []
        # Grab the install_requires=[...] list
        m = re.search(r"install_requires\s*=\s*\[(.*?)\]", text, re.DOTALL)
        if m:
            for item in re.findall(r"""['"]([^'"]+)['"]""", m.group(1)):
                parsed = re.match(r"^([A-Za-z0-9_.\-]+)\s*(.*)", item.strip())
                if parsed:
                    deps.append(self._dep(parsed.group(1), parsed.group(2).strip(), eco))
        return deps

    def _parse_pyproject_toml(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``[project] dependencies`` from pyproject.toml (simple TOML subset)."""
        deps: List[Dict[str, str]] = []
        # Look for dependencies = [ ... ]
        m = re.search(r"(?:^|\n)\s*dependencies\s*=\s*\[(.*?)\]", text, re.DOTALL)
        if m:
            for item in re.findall(r"""['"]([^'"]+)['"]""", m.group(1)):
                item = re.sub(r"\[.*?\]", "", item)
                parsed = re.match(r"^([A-Za-z0-9_.\-]+)\s*(.*)", item.strip())
                if parsed:
                    deps.append(self._dep(parsed.group(1), parsed.group(2).strip(), eco))
        return deps

    # ── Node.js ───────────────────────────────────────────────────────────

    def _parse_package_json(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``package.json`` dependencies and devDependencies."""
        deps: List[Dict[str, str]] = []
        try:
            data = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            return deps
        for section in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            group = data.get(section)
            if isinstance(group, dict):
                for name, version_spec in group.items():
                    deps.append(self._dep(name, str(version_spec), eco))
        return deps

    def _parse_package_lock_json(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``package-lock.json`` top-level dependencies."""
        deps: List[Dict[str, str]] = []
        try:
            data = json.loads(text)
        except (json.JSONDecodeError, ValueError):
            return deps
        # lockfile v2/v3 uses "packages", v1 uses "dependencies"
        packages = data.get("packages") or data.get("dependencies") or {}
        for key, info in packages.items():
            if not key:  # root entry in v2
                continue
            name = key.split("node_modules/")[-1] if "node_modules/" in key else key
            version = info.get("version", "")
            if name:
                deps.append(self._dep(name, version, eco))
        return deps

    # ── Rust ──────────────────────────────────────────────────────────────

    def _parse_cargo_toml(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``Cargo.toml`` [dependencies] and [dev-dependencies]."""
        deps: List[Dict[str, str]] = []
        in_deps = False
        for line in text.splitlines():
            stripped = line.strip()
            if re.match(r"^\[(dev-)?dependencies\]", stripped):
                in_deps = True
                continue
            elif stripped.startswith("["):
                in_deps = False
            if in_deps and "=" in stripped and not stripped.startswith("#"):
                parts = stripped.split("=", 1)
                name = parts[0].strip()
                raw_val = parts[1].strip().strip('"').strip("'")
                # Could be an inline table { version = "x" }
                ver_match = re.search(r'version\s*=\s*"([^"]*)"', raw_val)
                version_spec = ver_match.group(1) if ver_match else raw_val
                if name:
                    deps.append(self._dep(name, version_spec, eco))
        return deps

    # ── Go ────────────────────────────────────────────────────────────────

    def _parse_go_mod(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``go.mod`` require directives."""
        deps: List[Dict[str, str]] = []
        in_require = False
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("require ("):
                in_require = True
                continue
            if in_require and stripped == ")":
                in_require = False
                continue
            # Single-line require
            single = re.match(r"^require\s+(\S+)\s+(\S+)", stripped)
            if single:
                deps.append(self._dep(single.group(1), single.group(2), eco))
                continue
            if in_require:
                parts = stripped.split()
                if len(parts) >= 2 and not parts[0].startswith("//"):
                    deps.append(self._dep(parts[0], parts[1], eco))
        return deps

    # ── Java Maven ────────────────────────────────────────────────────────

    def _parse_pom_xml(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``pom.xml`` <dependency> elements (basic, ignores profiles)."""
        deps: List[Dict[str, str]] = []
        try:
            # Strip XML namespace for simpler xpath
            clean = re.sub(r'\s+xmlns\s*=\s*"[^"]*"', "", text, count=1)
            root = ET.fromstring(clean)
        except ET.ParseError:
            return deps
        for dep_el in root.iter("dependency"):
            group = dep_el.findtext("groupId", "")
            artifact = dep_el.findtext("artifactId", "")
            version = dep_el.findtext("version", "")
            if artifact:
                full_name = f"{group}:{artifact}" if group else artifact
                deps.append(self._dep(full_name, version, eco))
        return deps

    # ── Ruby ──────────────────────────────────────────────────────────────

    def _parse_gemfile(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``Gemfile`` gem directives."""
        deps: List[Dict[str, str]] = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                continue
            m = re.match(
                r"""gem\s+['"]([^'"]+)['"]\s*(?:,\s*['"]([^'"]*)['"]\s*)?""",
                stripped,
            )
            if m:
                deps.append(self._dep(m.group(1), m.group(2) or "", eco))
        return deps

    # ── C# / .NET ─────────────────────────────────────────────────────────

    def _parse_csproj(self, text: str, eco: str) -> List[Dict[str, str]]:
        """Parse ``*.csproj`` <PackageReference> elements."""
        deps: List[Dict[str, str]] = []
        try:
            root = ET.fromstring(text)
        except ET.ParseError:
            return deps
        for ref in root.iter("PackageReference"):
            name = ref.get("Include", "") or ref.get("include", "")
            version = ref.get("Version", "") or ref.get("version", "")
            if name:
                deps.append(self._dep(name, version, eco))
        return deps

    # ══════════════════════════════════════════════════════════════════════
    #  License detection
    # ══════════════════════════════════════════════════════════════════════

    def _detect_license(self, root: Path) -> Dict[str, Optional[str]]:
        """Scan for LICENSE/COPYING files and fingerprint the license type."""
        for lf_name in self._LICENSE_FILENAMES:
            lf_path = root / lf_name
            if lf_path.is_file():
                try:
                    content = lf_path.read_text(encoding="utf-8", errors="ignore").lower()
                except Exception:
                    continue
                for spdx_id, fingerprint, confidence in self._LICENSE_SIGNATURES:
                    if re.search(fingerprint, content):
                        # Disambiguate BSD-2 vs BSD-3 when both share a fingerprint
                        if spdx_id in ("BSD-3-Clause", "BSD-2-Clause"):
                            spdx_id = self._disambiguate_bsd(content)
                        return {
                            "type": spdx_id,
                            "file": lf_name,
                            "confidence": confidence,
                        }
                # File exists but no fingerprint matched
                return {"type": "Unknown", "file": lf_name, "confidence": "low"}
        return {"type": None, "file": None, "confidence": None}

    @staticmethod
    def _disambiguate_bsd(content: str) -> str:
        """Distinguish BSD-2-Clause from BSD-3-Clause by clause count."""
        if "neither the name" in content or "the names of its contributors" in content:
            return "BSD-3-Clause"
        return "BSD-2-Clause"

    # ══════════════════════════════════════════════════════════════════════
    #  Vulnerability check (offline heuristic)
    # ══════════════════════════════════════════════════════════════════════

    def _check_vulnerabilities(
        self, deps: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """Check dependencies against the built-in vulnerability database.

        Matching is performed when a pinned or upper-bounded version can be
        extracted and compared to the ``below`` threshold in the DB.
        """
        findings: List[Dict[str, str]] = []
        for dep in deps:
            key = (dep["ecosystem"], dep["name"].lower())
            entries = self._VULN_DB.get(key)
            if not entries:
                continue

            version_tuple = self._extract_version_tuple(dep["version_spec"])
            if version_tuple is None:
                continue  # Can't compare — skip

            for entry in entries:
                if version_tuple < entry["below"]:
                    findings.append({
                        "package": dep["name"],
                        "installed_version": dep["version_spec"],
                        "severity": entry["severity"],
                        "advisory": entry["advisory"],
                    })
        return findings

    @staticmethod
    def _extract_version_tuple(spec: str) -> Optional[Tuple[int, ...]]:
        """Best-effort extraction of a comparable version tuple from a spec.

        Handles pinned versions (``==1.2.3``), bare versions (``1.2.3``),
        and upper bounds (``<=1.2.3``, ``<1.2.3``).  For ranges like
        ``>=1.0,<2.0`` the upper bound is used.  Returns *None* if no
        version number can be extracted.
        """
        if not spec:
            return None
        # Prefer the last version-like substring (upper bound in a range)
        versions = re.findall(r"(\d+(?:\.\d+)+)", spec)
        if not versions:
            return None
        raw = versions[-1] if len(versions) > 1 else versions[0]
        try:
            return tuple(int(p) for p in raw.split("."))
        except ValueError:
            return None

    # ══════════════════════════════════════════════════════════════════════
    #  Helpers
    # ══════════════════════════════════════════════════════════════════════

    @staticmethod
    def _dep(name: str, version_spec: str, ecosystem: str) -> Dict[str, str]:
        """Create a normalised dependency dict."""
        return {
            "name": name.strip(),
            "version_spec": version_spec.strip() if version_spec else "",
            "ecosystem": ecosystem,
        }

    @staticmethod
    def _all_deduped_from_graph(
        graph: Dict[str, List[Dict[str, str]]]
    ) -> List[Dict[str, str]]:
        """Flatten and deduplicate the dependency graph."""
        seen: set = set()
        result: List[Dict[str, str]] = []
        for deps in graph.values():
            for dep in deps:
                key = (dep["name"].lower(), dep["ecosystem"])
                if key not in seen:
                    seen.add(key)
                    result.append(dep)
        return result

    @staticmethod
    def _empty_result(message: str) -> Dict[str, Any]:
        """Return a valid but empty scan result with an explanatory summary."""
        return {
            "manifests_found": [],
            "total_dependencies": 0,
            "dependencies_by_ecosystem": {},
            "dependency_graph": {},
            "license": {"type": None, "file": None, "confidence": None},
            "vulnerabilities": [],
            "unconstrained_versions": [],
            "summary": message,
        }
