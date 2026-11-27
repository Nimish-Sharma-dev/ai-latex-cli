"""
Equation Renderer — Validates, formats, and wraps LaTeX math expressions.
Supports numbered/unnumbered equations, align environments, and equation arrays.
"""

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class EquationIssue:
    """A detected issue in a LaTeX equation."""
    equation_num: int
    severity: str
    rule: str
    message: str


@dataclass
class EquationReport:
    """Validation report for equations in a document."""
    total_equations: int = 0
    inline_math: int = 0
    display_math: int = 0
    environments: dict = field(default_factory=dict)
    issues: list = field(default_factory=list)
    is_valid: bool = True

    @property
    def summary(self) -> str:
        return (
            f"{self.total_equations} equations "
            f"({self.inline_math} inline, {self.display_math} display) | "
            f"{len(self.issues)} issues"
        )


class EquationRenderer:
    """Validates and generates LaTeX math environments."""

    MATH_ENVS = [
        "equation", "equation*", "align", "align*",
        "gather", "gather*", "multline", "multline*",
        "eqnarray", "eqnarray*", "flalign", "flalign*",
        "split", "cases", "matrix", "bmatrix", "pmatrix",
    ]

    BRACKET_PAIRS = {"{": "}", "(": ")", "[": "]"}

    def validate_document(self, tex_text: str) -> EquationReport:
        """Scan a LaTeX document and validate all math expressions."""
        report = EquationReport()

        inline_matches = re.findall(r"(?<![\\])\$(?!\$)(.+?)(?<![\\])\$", tex_text)
        report.inline_math = len(inline_matches)

        display_dollar = re.findall(r"\$\$(.+?)\$\$", tex_text, re.DOTALL)
        display_bracket = re.findall(r"\\\[(.+?)\\\]", tex_text, re.DOTALL)
        report.display_math = len(display_dollar) + len(display_bracket)

        for env in self.MATH_ENVS:
            escaped = re.escape(env)
            matches = re.findall(rf"\\begin\{{{escaped}\}}", tex_text)
            if matches:
                report.environments[env] = len(matches)

        report.total_equations = report.inline_math + report.display_math + sum(report.environments.values())

        eq_num = 0
        all_math = inline_matches + display_dollar + display_bracket
        for expr in all_math:
            eq_num += 1
            balance_issue = self._check_brackets(expr)
            if balance_issue:
                report.issues.append(
                    EquationIssue(eq_num, "error", "UNBALANCED_BRACKETS", balance_issue)
                )

        for env in self.MATH_ENVS:
            escaped = re.escape(env)
            begins = len(re.findall(rf"\\begin\{{{escaped}\}}", tex_text))
            ends = len(re.findall(rf"\\end\{{{escaped}\}}", tex_text))
            if begins != ends:
                report.issues.append(
                    EquationIssue(0, "error", "UNMATCHED_ENV",
                                  f"\\begin{{{env}}} count ({begins}) != \\end{{{env}}} count ({ends})")
                )

        report.is_valid = not any(i.severity == "error" for i in report.issues)
        return report

    def wrap_equation(self, expression: str, numbered: bool = True, label: Optional[str] = None) -> str:
        """Wrap a math expression in an equation environment."""
        env = "equation" if numbered else "equation*"
        lines = [f"\\begin{{{env}}}"]
        if label and numbered:
            lines.append(f"  \\label{{{label}}}")
        lines.append(f"  {expression.strip()}")
        lines.append(f"\\end{{{env}}}")
        return "\n".join(lines)

    def wrap_align(self, expressions: list, numbered: bool = True) -> str:
        """Wrap multiple expressions in an align environment."""
        env = "align" if numbered else "align*"
        lines = [f"\\begin{{{env}}}"]
        for i, expr in enumerate(expressions):
            suffix = " \\\\" if i < len(expressions) - 1 else ""
            lines.append(f"  {expr.strip()}{suffix}")
        lines.append(f"\\end{{{env}}}")
        return "\n".join(lines)

    def wrap_cases(self, cases: list) -> str:
        """Generate a cases environment from (expression, condition) pairs."""
        lines = ["\\begin{equation}", "  f(x) = \\begin{cases}"]
        for i, (expr, cond) in enumerate(cases):
            suffix = " \\\\" if i < len(cases) - 1 else ""
            lines.append(f"    {expr} & \\text{{if }} {cond}{suffix}")
        lines.append("  \\end{cases}")
        lines.append("\\end{equation}")
        return "\n".join(lines)

    def _check_brackets(self, expr: str) -> Optional[str]:
        """Check bracket balance in a math expression."""
        stack = []
        for ch in expr:
            if ch in self.BRACKET_PAIRS:
                stack.append(ch)
            elif ch in self.BRACKET_PAIRS.values():
                if not stack:
                    return f"Unexpected closing '{ch}'"
                opener = stack.pop()
                if self.BRACKET_PAIRS.get(opener) != ch:
                    return f"Mismatched brackets: '{opener}' closed with '{ch}'"
        if stack:
            return f"Unclosed brackets: {''.join(stack)}"
        return None
