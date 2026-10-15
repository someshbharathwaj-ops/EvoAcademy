"""Code safety and syntax validation guardrail using Python AST parsing.

Extracts code snippets from markdown fenced blocks and structured response
fields, executes static AST syntax parsing for Python code, reports exact line
and column locations of syntax errors, and enforces strict non-execution.
"""

import ast
import re
from typing import Any, Optional
from pydantic import BaseModel, Field

from app.guardrails.factual import (
    BaseGuardrail,
    GuardrailCheckResult,
    GuardrailFinding,
    GuardrailSeverity,
    RecommendedAction,
)
from app.models.knowledge import KnowledgeChunk

# Regex for Markdown fenced code blocks
# Group 1: language tag (optional), Group 2: code body
_CODE_BLOCK_REGEX = re.compile(
    r"```([a-zA-Z0-9_\-\+]*)\s*\n(.*?)```",
    re.DOTALL,
)

PYTHON_LANGUAGES = {"python", "py", "python3"}
KNOWN_NON_PYTHON_LANGUAGES = {
    "javascript", "js", "typescript", "ts", "c", "cpp", "c++",
    "java", "rust", "go", "julia", "r", "bash", "sh", "sql", "html", "css", "json"
}


class CodeSnippet(BaseModel):
    """Extracted code snippet with language and location metadata."""

    code: str
    language: str
    source_location: str  # e.g., 'code field', 'markdown block 1'


class CodeGuardrail(BaseGuardrail):
    """Inspects code snippets for static syntax validity and language support.

    IMPORTANT SAFETY & DESIGN LIMITATIONS:
        1. This guardrail validates SYNTAX ONLY using Python's standard `ast.parse()`.
        2. It does NOT evaluate algorithmic correctness, numerical accuracy, or termination.
           (e.g., a function returning a constant is syntactically valid but algorithmically wrong).
        3. Generated code is NEVER executed, evaluated with eval(), or run in subprocesses.
        4. Non-Python snippets are flagged as unvalidated rather than failing or false-validating.
        5. Responses containing no code pass validation cleanly.
    """

    def __init__(self, sanitize_unsafe_calls: bool = True) -> None:
        self.sanitize_unsafe_calls = sanitize_unsafe_calls

    def validate(
        self,
        candidate_response: Any,
        evidence: list[KnowledgeChunk],
        **kwargs: Any,
    ) -> GuardrailCheckResult:
        """Extracts and parses code snippets in candidate_response.

        Args:
            candidate_response: Candidate MentorResponse or GeneratedContent.
            evidence: Retrieved literature chunks (unused for syntax parsing).

        Returns:
            GuardrailCheckResult indicating code validity and syntax errors.
        """
        findings: list[GuardrailFinding] = []
        violations: list[str] = []
        suggestions: list[str] = []

        snippets = self._extract_snippets(candidate_response)

        # Responses with no code pass cleanly
        if not snippets:
            return GuardrailCheckResult(
                passed=True,
                guardrail_name="code",
                violations=[],
                remediation_suggestions=[],
                findings=[],
            )

        for snippet in snippets:
            code_text = snippet.code.strip()
            # Empty code blocks are harmless and pass cleanly
            if not code_text:
                continue

            lang = snippet.language.lower().strip()

            # Determine whether this is Python code
            is_python = False
            if lang in PYTHON_LANGUAGES or not lang:
                # If untagged, heuristic check: looks like Python or generic pseudocode
                is_python = True
            elif lang in KNOWN_NON_PYTHON_LANGUAGES:
                findings.append(
                    GuardrailFinding(
                        guardrail="code",
                        severity=GuardrailSeverity.INFO,
                        code="CODE_UNVALIDATED_LANG",
                        message=f"Code snippet in '{snippet.language}' could not be parsed; parser only available for Python.",
                        location=snippet.source_location,
                        recommended_action=RecommendedAction.ALLOW,
                    )
                )
                continue

            if is_python:
                self._validate_python_syntax(
                    code_text=code_text,
                    location=snippet.source_location,
                    findings=findings,
                    violations=violations,
                    suggestions=suggestions,
                )

        has_errors = any(f.severity == GuardrailSeverity.ERROR for f in findings)

        return GuardrailCheckResult(
            passed=not has_errors,
            guardrail_name="code",
            violations=violations,
            remediation_suggestions=suggestions,
            findings=findings,
        )

    def _validate_python_syntax(
        self,
        code_text: str,
        location: str,
        findings: list[GuardrailFinding],
        violations: list[str],
        suggestions: list[str],
    ) -> None:
        """Validate Python syntax via ast.parse without code execution."""
        try:
            ast.parse(code_text, filename="<candidate_code>")
            # Note: ast.parse succeeds on valid syntax.
            # Static syntax validation does NOT imply algorithmic correctness.
        except SyntaxError as err:
            line_no = err.lineno or 1
            col_offset = err.offset or 1
            err_msg = err.msg or "Invalid syntax"
            err_line = err.text.strip() if err.text else ""

            msg = f"Python syntax error at line {line_no}, col {col_offset}: {err_msg}"
            if err_line:
                msg += f" in '{err_line}'"

            loc = f"{location} (line {line_no}:{col_offset})"
            violations.append(msg)
            suggestions.append(f"Correct Python syntax around line {line_no}: {err_msg}")
            findings.append(
                GuardrailFinding(
                    guardrail="code",
                    severity=GuardrailSeverity.ERROR,
                    code="CODE_SYNTAX_ERROR",
                    message=msg,
                    location=loc,
                    recommended_action=RecommendedAction.REVISE,
                )
            )
        except Exception as exc:
            # Handle non-syntax parsing exceptions safely
            msg = f"Code parsing failure at {location}: {str(exc)}"
            violations.append(msg)
            findings.append(
                GuardrailFinding(
                    guardrail="code",
                    severity=GuardrailSeverity.ERROR,
                    code="CODE_PARSE_FAILURE",
                    message=msg,
                    location=location,
                    recommended_action=RecommendedAction.REVISE,
                )
            )

    def _extract_snippets(self, candidate_response: Any) -> list[CodeSnippet]:
        """Extract all code snippets from candidate attributes and markdown fences."""
        snippets: list[CodeSnippet] = []

        # 1. Structured .code attribute
        direct_code = getattr(candidate_response, "code", None)
        if direct_code and isinstance(direct_code, str) and direct_code.strip():
            snippets.append(
                CodeSnippet(
                    code=direct_code,
                    language="python",
                    source_location="response.code",
                )
            )

        # 2. Markdown fences inside answer text
        answer_text = str(getattr(candidate_response, "answer", "") or "")
        block_idx = 1
        for match in _CODE_BLOCK_REGEX.finditer(answer_text):
            lang = match.group(1).strip()
            body = match.group(2)
            snippets.append(
                CodeSnippet(
                    code=body,
                    language=lang or "python",
                    source_location=f"answer fenced block #{block_idx}",
                )
            )
            block_idx += 1

        # 3. Markdown fences inside explanation text
        explanation_text = str(getattr(candidate_response, "explanation", "") or "")
        exp_idx = 1
        for match in _CODE_BLOCK_REGEX.finditer(explanation_text):
            lang = match.group(1).strip()
            body = match.group(2)
            snippets.append(
                CodeSnippet(
                    code=body,
                    language=lang or "python",
                    source_location=f"explanation fenced block #{exp_idx}",
                )
            )
            exp_idx += 1

        # 4. Markdown fences inside sections
        sections = getattr(candidate_response, "sections", []) or []
        for sec in sections:
            sec_content = getattr(sec, "content", "") or ""
            sec_title = getattr(sec, "title", "section")
            for match in _CODE_BLOCK_REGEX.finditer(sec_content):
                lang = match.group(1).strip()
                body = match.group(2)
                snippets.append(
                    CodeSnippet(
                        code=body,
                        language=lang or "python",
                        source_location=f"section '{sec_title}' fenced block",
                    )
                )

        # 4. Check for unclosed fence (malformed markdown)
        # If there is an odd number of triple backticks in answer
        if answer_text.count("```") % 2 != 0:
            # Locate trailing unclosed code block
            parts = answer_text.rsplit("```", 1)
            if len(parts) == 2 and parts[1].strip():
                # Attempt to extract first line as possible lang
                lines = parts[1].strip().split("\n", 1)
                first_line = lines[0].strip()
                if first_line in PYTHON_LANGUAGES or first_line in KNOWN_NON_PYTHON_LANGUAGES:
                    lang = first_line
                    body = lines[1] if len(lines) > 1 else ""
                else:
                    lang = "python"
                    body = parts[1].strip()
                snippets.append(
                    CodeSnippet(
                        code=body,
                        language=lang,
                        source_location="unclosed fenced block",
                    )
                )

        return snippets
