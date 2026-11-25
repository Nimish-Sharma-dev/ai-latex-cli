"""
Template Inheritance Engine: Jinja2-like template composition and variable
interpolation for LaTeX documents, implemented in pure Python (no Jinja2).

Supports variable substitution, conditional blocks (if/elif/else), for-loops
with dot-notation access, template inheritance (extends/block/super), include
directives, comment tags, LaTeX-safe auto-escaping, and built-in filters.
"""

import re
import os
from pathlib import Path
from typing import Callable, Any, Dict, List, Optional, Union


# ---------------------------------------------------------------------------
# LaTeX escaping
# ---------------------------------------------------------------------------

_LATEX_SPECIAL_CHARS: Dict[str, str] = {
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}

_LATEX_ESCAPE_RE = re.compile(
    "[" + re.escape("".join(_LATEX_SPECIAL_CHARS.keys())) + "]"
)


def latex_escape(text: str) -> str:
    """Escape LaTeX special characters in *text*.

    Characters escaped: ``& % $ # _ { } ~ ^``.
    """
    return _LATEX_ESCAPE_RE.sub(lambda m: _LATEX_SPECIAL_CHARS[m.group()], text)


# ---------------------------------------------------------------------------
# Built-in filters
# ---------------------------------------------------------------------------

def _filter_upper(value: Any) -> str:
    """Convert value to uppercase."""
    return str(value).upper()


def _filter_lower(value: Any) -> str:
    """Convert value to lowercase."""
    return str(value).lower()


def _filter_title(value: Any) -> str:
    """Convert value to title-case."""
    return str(value).title()


def _filter_capitalize(value: Any) -> str:
    """Capitalize the first character of *value*."""
    return str(value).capitalize()


def _filter_default(value: Any, fallback: str = "") -> Any:
    """Return *fallback* when *value* is ``None`` or the empty string."""
    if value is None or value == "":
        return fallback
    return value


def _filter_raw(value: Any) -> "_RawString":
    """Mark *value* so that the auto-escaper leaves it untouched."""
    return _RawString(str(value))


def _filter_join(value: Any, separator: str = ", ") -> str:
    """Join an iterable with *separator*."""
    if isinstance(value, (list, tuple)):
        return separator.join(str(v) for v in value)
    return str(value)


def _filter_truncate(value: Any, length: int = 255) -> str:
    """Truncate *value* to *length* characters, appending ``...`` if needed."""
    s = str(value)
    length = int(length)
    if len(s) <= length:
        return s
    return s[:length] + "..."


def _filter_latex_escape(value: Any) -> "_RawString":
    """Explicitly escape LaTeX special characters and mark as raw.

    The result is already escaped, so the auto-escaper must skip it.
    """
    return _RawString(latex_escape(str(value)))


# ---------------------------------------------------------------------------
# Sentinel wrapper to skip auto-escaping
# ---------------------------------------------------------------------------

class _RawString(str):
    """A string sub-class whose presence signals the renderer to skip
    automatic LaTeX escaping.
    """


# ---------------------------------------------------------------------------
# Tokeniser
# ---------------------------------------------------------------------------

# Order matters: comment must be matched before tag/variable tokens.
_TOKEN_RE = re.compile(
    r"(\{#.*?#\})"          # comment
    r"|(\{%[-\s].*?[-\s]%\})"  # tag  (allow optional whitespace-control dash)
    r"|(\{\{.*?\}\})",      # variable
    re.DOTALL,
)

_TAG_RE = re.compile(r"\{%[-\s]?\s*(.*?)\s*[-\s]?%\}", re.DOTALL)
_VAR_RE = re.compile(r"\{\{\s*(.*?)\s*\}\}")
_COMMENT_RE = re.compile(r"\{#.*?#\}", re.DOTALL)

# Tag keywords
_EXTENDS_RE = re.compile(r'^extends\s+["\'](.+?)["\']$')
_BLOCK_RE = re.compile(r"^block\s+(\w+)$")
_ENDBLOCK_RE = re.compile(r"^endblock(?:\s+\w+)?$")
_IF_RE = re.compile(r"^if\s+(.+)$")
_ELIF_RE = re.compile(r"^elif\s+(.+)$")
_ELSE_RE = re.compile(r"^else$")
_ENDIF_RE = re.compile(r"^endif$")
_FOR_RE = re.compile(r"^for\s+(\w+)\s+in\s+(.+)$")
_ENDFOR_RE = re.compile(r"^endfor$")
_INCLUDE_RE = re.compile(r'^include\s+["\'](.+?)["\']$')


# ---------------------------------------------------------------------------
# AST node types
# ---------------------------------------------------------------------------

class _TextNode:
    """Literal text."""
    __slots__ = ("text",)

    def __init__(self, text: str):
        self.text = text


class _VarNode:
    """Variable interpolation node: ``{{ expr | filter }}``.

    *expression* is the variable reference (possibly with dot notation),
    *filters* is a list of ``(name, args)`` tuples.
    """
    __slots__ = ("expression", "filters")

    def __init__(self, expression: str, filters: list):
        self.expression = expression
        self.filters = filters


class _IfNode:
    """Conditional block.  *branches* is a list of ``(condition_str | None, body_nodes)``
    where ``None`` means the ``else`` branch."""
    __slots__ = ("branches",)

    def __init__(self):
        self.branches: List[tuple] = []


class _ForNode:
    """For-loop node."""
    __slots__ = ("loop_var", "iterable_expr", "body")

    def __init__(self, loop_var: str, iterable_expr: str):
        self.loop_var = loop_var
        self.iterable_expr = iterable_expr
        self.body: list = []


class _BlockNode:
    """Named block (used in inheritance)."""
    __slots__ = ("name", "body")

    def __init__(self, name: str):
        self.name = name
        self.body: list = []


class _IncludeNode:
    """Include another template file."""
    __slots__ = ("template_name",)

    def __init__(self, template_name: str):
        self.template_name = template_name


class _SuperNode:
    """Placeholder for ``{{ super() }}`` inside a block override."""


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class _Parser:
    """Tokenise a template string into an AST (list of nodes)."""

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.tokens: list = self._tokenise()
        self.idx = 0

    # -- tokeniser ----------------------------------------------------------

    def _tokenise(self) -> list:
        """Split *source* into a flat list of ``(type, payload)`` tokens."""
        tokens: list = []
        pos = 0
        for m in _TOKEN_RE.finditer(self.source):
            start, end = m.span()
            if start > pos:
                tokens.append(("text", self.source[pos:start]))
            raw = m.group()
            if m.group(1):  # comment → discard
                pass
            elif m.group(2):  # tag
                inner = _TAG_RE.match(raw)
                tokens.append(("tag", inner.group(1) if inner else ""))
            elif m.group(3):  # variable
                inner = _VAR_RE.match(raw)
                tokens.append(("var", inner.group(1) if inner else ""))
            pos = end
        if pos < len(self.source):
            tokens.append(("text", self.source[pos:]))
        return tokens

    # -- helpers ------------------------------------------------------------

    def _peek(self):
        if self.idx < len(self.tokens):
            return self.tokens[self.idx]
        return None

    def _advance(self):
        tok = self.tokens[self.idx]
        self.idx += 1
        return tok

    # -- recursive descent --------------------------------------------------

    def parse(self) -> list:
        """Return a list of AST nodes."""
        return self._parse_nodes()

    def _parse_nodes(self, stop_tags: Optional[set] = None) -> list:
        nodes: list = []
        while self.idx < len(self.tokens):
            ttype, tval = self._peek()

            if ttype == "text":
                self._advance()
                nodes.append(_TextNode(tval))

            elif ttype == "var":
                self._advance()
                nodes.append(self._parse_var(tval))

            elif ttype == "tag":
                # Check if this tag is a stop-word for the caller
                tag_keyword = tval.split()[0] if tval else ""
                if stop_tags and tag_keyword in stop_tags:
                    break  # don't consume — let caller handle it

                if _IF_RE.match(tval):
                    nodes.append(self._parse_if())
                elif _FOR_RE.match(tval):
                    nodes.append(self._parse_for())
                elif _BLOCK_RE.match(tval):
                    nodes.append(self._parse_block())
                elif _EXTENDS_RE.match(tval):
                    # Extends must be recorded but not emitted as a node
                    self._advance()
                    # Caller should extract extends before full parse;
                    # we return a text marker the engine can inspect.
                    nodes.append(("extends", _EXTENDS_RE.match(tval).group(1)))
                elif _INCLUDE_RE.match(tval):
                    self._advance()
                    nodes.append(_IncludeNode(_INCLUDE_RE.match(tval).group(1)))
                else:
                    # Unknown tag — emit as text to be safe
                    self._advance()
                    nodes.append(_TextNode(""))
            else:
                self._advance()
        return nodes

    # -- variable node ------------------------------------------------------

    @staticmethod
    def _parse_var(raw: str):
        """Parse ``expr | filter1 | filter2(arg)`` into a _VarNode or _SuperNode."""
        raw = raw.strip()
        if raw == "super()":
            return _SuperNode()

        parts = _split_filters(raw)
        expression = parts[0].strip()
        filters: list = []
        for f in parts[1:]:
            f = f.strip()
            m = re.match(r"(\w+)\((.+)\)$", f)
            if m:
                fname = m.group(1)
                arg = m.group(2).strip().strip("\"'")
                filters.append((fname, [arg]))
            else:
                filters.append((f, []))
        return _VarNode(expression, filters)

    # -- if / elif / else ---------------------------------------------------

    def _parse_if(self) -> _IfNode:
        node = _IfNode()
        # consume {% if condition %}
        _, tval = self._advance()
        condition = _IF_RE.match(tval).group(1)
        body = self._parse_nodes(stop_tags={"elif", "else", "endif"})
        node.branches.append((condition, body))

        while self.idx < len(self.tokens):
            _, tval = self._peek()
            if _ELIF_RE.match(tval):
                self._advance()
                cond = _ELIF_RE.match(tval).group(1)
                body = self._parse_nodes(stop_tags={"elif", "else", "endif"})
                node.branches.append((cond, body))
            elif _ELSE_RE.match(tval):
                self._advance()
                body = self._parse_nodes(stop_tags={"endif"})
                node.branches.append((None, body))
            elif _ENDIF_RE.match(tval):
                self._advance()
                break
            else:
                break
        return node

    # -- for ----------------------------------------------------------------

    def _parse_for(self) -> _ForNode:
        _, tval = self._advance()
        m = _FOR_RE.match(tval)
        node = _ForNode(m.group(1), m.group(2).strip())
        node.body = self._parse_nodes(stop_tags={"endfor"})
        # consume {% endfor %}
        if self.idx < len(self.tokens):
            self._advance()
        return node

    # -- block --------------------------------------------------------------

    def _parse_block(self) -> _BlockNode:
        _, tval = self._advance()
        name = _BLOCK_RE.match(tval).group(1)
        node = _BlockNode(name)
        node.body = self._parse_nodes(stop_tags={"endblock"})
        if self.idx < len(self.tokens):
            self._advance()
        return node


def _split_filters(raw: str) -> List[str]:
    """Split a variable expression on ``|`` that is *not* inside parentheses
    or quotes, so that ``default("a|b")`` is not broken up."""
    parts: list = []
    current: list = []
    depth = 0
    in_str: Optional[str] = None
    for ch in raw:
        if in_str:
            current.append(ch)
            if ch == in_str:
                in_str = None
            continue
        if ch in ('"', "'"):
            in_str = ch
            current.append(ch)
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "|" and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return parts


# ---------------------------------------------------------------------------
# Renderer
# ---------------------------------------------------------------------------

class _Renderer:
    """Walk the AST and produce the rendered string."""

    def __init__(
        self,
        engine: "TemplateEngine",
        context: Dict[str, Any],
        *,
        parent_blocks: Optional[Dict[str, list]] = None,
    ):
        self.engine = engine
        self.context = dict(context)
        # Blocks defined in the *parent* template, keyed by name → body nodes.
        # Used for {{ super() }}.
        self.parent_blocks = parent_blocks or {}

    # -- public -------------------------------------------------------------

    def render(self, nodes: list) -> str:
        """Render a list of AST nodes into a string."""
        parts: list = []
        for node in nodes:
            parts.append(self._render_node(node))
        return "".join(parts)

    # -- dispatch -----------------------------------------------------------

    def _render_node(self, node) -> str:  # noqa: C901
        if isinstance(node, _TextNode):
            return node.text

        if isinstance(node, _VarNode):
            return self._render_var(node)

        if isinstance(node, _IfNode):
            return self._render_if(node)

        if isinstance(node, _ForNode):
            return self._render_for(node)

        if isinstance(node, _BlockNode):
            return self._render_block(node)

        if isinstance(node, _IncludeNode):
            return self._render_include(node)

        if isinstance(node, _SuperNode):
            return self._render_super()

        # (extends, name) tuple — ignore during rendering; handled upstream
        if isinstance(node, tuple) and node[0] == "extends":
            return ""

        return ""

    # -- variable -----------------------------------------------------------

    def _render_var(self, node: _VarNode) -> str:
        value = self._resolve(node.expression)
        skip_escape = False
        for fname, fargs in node.filters:
            value, skip_escape = self._apply_filter(fname, value, fargs, skip_escape)
        if isinstance(value, _RawString):
            skip_escape = True
        if value is None:
            value = ""
        text = str(value)
        if not skip_escape:
            text = latex_escape(text)
        return text

    def _apply_filter(
        self, name: str, value: Any, args: list, skip_escape: bool
    ) -> tuple:
        """Apply a named filter and return ``(new_value, skip_escape)``."""
        func = self.engine._filters.get(name)
        if func is None:
            raise ValueError(f"Unknown filter: {name}")
        if args:
            # Convert numeric args
            converted = []
            for a in args:
                try:
                    converted.append(int(a))
                except (ValueError, TypeError):
                    converted.append(a)
            result = func(value, *converted)
        else:
            result = func(value)
        if isinstance(result, _RawString):
            skip_escape = True
        return result, skip_escape

    # -- conditionals -------------------------------------------------------

    def _render_if(self, node: _IfNode) -> str:
        for condition, body in node.branches:
            if condition is None:
                # else branch — always taken if reached
                return self.render(body)
            if self._eval_condition(condition):
                return self.render(body)
        return ""

    def _eval_condition(self, expr: str) -> bool:
        """Evaluate a simple condition expression.

        Supported forms:
        - ``variable`` — truthy test
        - ``not variable``
        - ``variable == "literal"`` / ``variable == number``
        - ``variable != "literal"``
        """
        expr = expr.strip()

        # ``not <expr>``
        if expr.startswith("not "):
            return not self._eval_condition(expr[4:])

        # Equality / inequality
        for op in ("!=", "=="):
            if op in expr:
                lhs, rhs = expr.split(op, 1)
                lhs_val = self._resolve(lhs.strip())
                rhs_val = self._parse_literal(rhs.strip())
                if op == "==":
                    return lhs_val == rhs_val
                return lhs_val != rhs_val

        # Simple truthy
        val = self._resolve(expr)
        return bool(val)

    @staticmethod
    def _parse_literal(raw: str) -> Any:
        """Parse a literal value from a condition RHS."""
        if (raw.startswith('"') and raw.endswith('"')) or (
            raw.startswith("'") and raw.endswith("'")
        ):
            return raw[1:-1]
        if raw.lower() == "true":
            return True
        if raw.lower() == "false":
            return False
        if raw.lower() == "none":
            return None
        try:
            return int(raw)
        except ValueError:
            pass
        try:
            return float(raw)
        except ValueError:
            pass
        return raw

    # -- for ----------------------------------------------------------------

    def _render_for(self, node: _ForNode) -> str:
        iterable = self._resolve(node.iterable_expr)
        if not iterable:
            return ""
        parts: list = []
        saved = self.context.get(node.loop_var, _MISSING)
        for item in iterable:
            self.context[node.loop_var] = item
            parts.append(self.render(node.body))
        # Restore previous value
        if saved is _MISSING:
            self.context.pop(node.loop_var, None)
        else:
            self.context[node.loop_var] = saved
        return "".join(parts)

    # -- block / super ------------------------------------------------------

    def _render_block(self, node: _BlockNode) -> str:
        return self.render(node.body)

    def _render_super(self) -> str:
        """Render ``{{ super() }}`` by looking up the parent block content.

        The engine sets *parent_blocks* when rendering a child template so that
        this call can find the original parent content.
        """
        # The engine communicates the current block name via context.
        block_name = self.context.get("__current_block__")
        if block_name and block_name in self.parent_blocks:
            parent_body = self.parent_blocks[block_name]
            return self.render(parent_body)
        return ""

    # -- include ------------------------------------------------------------

    def _render_include(self, node: _IncludeNode) -> str:
        source = self.engine._load_template(node.template_name)
        parser = _Parser(source)
        ast = parser.parse()
        return self.render(ast)

    # -- variable resolution ------------------------------------------------

    def _resolve(self, expr: str) -> Any:
        """Resolve a dotted variable expression against *self.context*.

        Examples: ``title``, ``item.name``, ``config.font.size``.
        """
        expr = expr.strip()
        parts = expr.split(".")
        value: Any = self.context
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            elif hasattr(value, part):
                value = getattr(value, part)
            else:
                return None
        return value


# Sentinel for missing dict keys during loop-variable save/restore.
_MISSING = object()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class TemplateEngine:
    """Pure-Python template engine with Jinja2-like syntax for LaTeX documents.

    Provides variable substitution, conditional blocks, for-loops, template
    inheritance (extends / block / super), include directives, comment removal,
    and LaTeX-safe auto-escaping.

    Parameters
    ----------
    template_dirs : list of str or Path, optional
        Directories to search when resolving ``{% extends %}`` and
        ``{% include %}`` directives.  Searched in order.

    Examples
    --------
    >>> engine = TemplateEngine()
    >>> engine.render_string("Hello {{ name }}!", {"name": "World"})
    'Hello World!'
    """

    def __init__(self, template_dirs: Optional[List[Union[str, Path]]] = None):
        self.template_dirs: List[Path] = [
            Path(d) for d in (template_dirs or [])
        ]
        self._filters: Dict[str, Callable] = {
            "upper": _filter_upper,
            "lower": _filter_lower,
            "title": _filter_title,
            "capitalize": _filter_capitalize,
            "default": _filter_default,
            "raw": _filter_raw,
            "join": _filter_join,
            "truncate": _filter_truncate,
            "latex_escape": _filter_latex_escape,
        }

    # -- public methods -----------------------------------------------------

    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        """Load and render a template file by name.

        The file is looked up in each directory in *template_dirs* in order.

        Parameters
        ----------
        template_name : str
            Filename (or relative path) of the template.
        context : dict
            Mapping of variable names to values passed into the template.

        Returns
        -------
        str
            The fully rendered LaTeX string.
        """
        source = self._load_template(template_name)
        return self.render_string(source, context)

    def render_string(self, template_string: str, context: Dict[str, Any]) -> str:
        """Render a template provided as an in-memory string.

        Parameters
        ----------
        template_string : str
            The template source text.
        context : dict
            Mapping of variable names to values passed into the template.

        Returns
        -------
        str
            The fully rendered LaTeX string.
        """
        # 1. Strip comments early so they don't interfere with parsing
        template_string = _COMMENT_RE.sub("", template_string)

        # 2. Parse
        parser = _Parser(template_string)
        ast = parser.parse()

        # 3. Handle extends / inheritance
        extends_name = self._extract_extends(ast)
        if extends_name:
            return self._render_with_inheritance(extends_name, ast, context)

        # 4. Normal render
        renderer = _Renderer(self, context)
        return renderer.render(ast)

    def register_filter(self, name: str, func: Callable) -> None:
        """Register a custom filter function.

        The function receives the value as its first argument and any
        parenthesised arguments as subsequent positional arguments.

        Parameters
        ----------
        name : str
            The filter name used in templates, e.g. ``{{ x | myfilter }}``.
        func : callable
            A callable ``(value, *args) -> Any``.
        """
        self._filters[name] = func

    # -- template loading ---------------------------------------------------

    def _load_template(self, name: str) -> str:
        """Locate and read a template file from *template_dirs*.

        Raises ``FileNotFoundError`` if the template cannot be found in any
        of the configured directories.
        """
        for d in self.template_dirs:
            path = d / name
            if path.is_file():
                return path.read_text(encoding="utf-8")
        raise FileNotFoundError(
            f"Template '{name}' not found in directories: "
            f"{[str(d) for d in self.template_dirs]}"
        )

    # -- inheritance --------------------------------------------------------

    @staticmethod
    def _extract_extends(ast: list) -> Optional[str]:
        """Return the parent template name if the AST contains an extends directive."""
        for node in ast:
            if isinstance(node, tuple) and node[0] == "extends":
                return node[1]
        return None

    @staticmethod
    def _collect_blocks(ast: list) -> Dict[str, _BlockNode]:
        """Walk the AST and collect top-level ``{% block %}`` nodes by name."""
        blocks: Dict[str, _BlockNode] = {}
        for node in ast:
            if isinstance(node, _BlockNode):
                blocks[node.name] = node
        return blocks

    def _render_with_inheritance(
        self,
        parent_name: str,
        child_ast: list,
        context: Dict[str, Any],
    ) -> str:
        """Render a child template that extends a parent.

        1. Load and parse the parent template.
        2. Collect child block overrides.
        3. Walk parent AST, replacing blocks with child overrides where present.
        4. If the parent itself extends a grandparent, recurse.
        """
        parent_source = self._load_template(parent_name)
        parent_source = _COMMENT_RE.sub("", parent_source)
        parent_parser = _Parser(parent_source)
        parent_ast = parent_parser.parse()

        # Recurse if the parent itself extends another template
        parent_extends = self._extract_extends(parent_ast)

        child_blocks = self._collect_blocks(child_ast)
        parent_blocks_map = self._collect_blocks(parent_ast)

        # Build a dict of parent block bodies for {{ super() }}
        parent_block_bodies: Dict[str, list] = {
            name: node.body for name, node in parent_blocks_map.items()
        }

        # Replace blocks in parent AST with child overrides
        merged_ast = self._merge_blocks(parent_ast, child_blocks)

        if parent_extends:
            # The merged AST becomes a "child" for the grandparent
            return self._render_with_inheritance(parent_extends, merged_ast, context)

        renderer = _Renderer(self, context, parent_blocks=parent_block_bodies)
        return self._render_ast_with_block_context(renderer, merged_ast, child_blocks, parent_block_bodies)

    def _render_ast_with_block_context(
        self,
        renderer: _Renderer,
        ast: list,
        child_blocks: Dict[str, _BlockNode],
        parent_block_bodies: Dict[str, list],
    ) -> str:
        """Render an AST, injecting ``__current_block__`` context for
        ``{{ super() }}`` support inside each block."""
        parts: list = []
        for node in ast:
            if isinstance(node, _BlockNode):
                renderer.context["__current_block__"] = node.name
                renderer.parent_blocks = parent_block_bodies
                parts.append(renderer.render(node.body))
                renderer.context.pop("__current_block__", None)
            else:
                parts.append(renderer._render_node(node))
        return "".join(parts)

    @staticmethod
    def _merge_blocks(parent_ast: list, child_blocks: Dict[str, _BlockNode]) -> list:
        """Return a new AST with parent blocks replaced by child overrides."""
        merged: list = []
        for node in parent_ast:
            if isinstance(node, _BlockNode) and node.name in child_blocks:
                merged.append(child_blocks[node.name])
            else:
                merged.append(node)
        return merged


# ---------------------------------------------------------------------------
# Module-level convenience helper
# ---------------------------------------------------------------------------

def render_template(template_string: str, context: Dict[str, Any]) -> str:
    """Render a template string with the given context.

    This is a convenience wrapper that creates a throw-away ``TemplateEngine``
    with no template directories configured.

    Parameters
    ----------
    template_string : str
        The template source text.
    context : dict
        Mapping of variable names to values.

    Returns
    -------
    str
        The rendered string.
    """
    return TemplateEngine().render_string(template_string, context)
