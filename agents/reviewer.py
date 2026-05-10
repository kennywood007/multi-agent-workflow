"""
Reviewer Agent - Reviews generated code changes for quality and correctness.
"""

from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class ReviewResult:
    """Represents a review result."""
    task_id: str
    approved: bool
    score: float  # 0.0 to 1.0
    issues: List[str]
    suggestions: List[str]
    comments: str


class ReviewerAgent:
    """
    Reviewer Agent reviews generated code changes for quality,
    correctness, and best practices compliance.
    """

    def __init__(self, model: str, temperature: float, system_prompt: str, api_client=None):
        self.model = model
        self.temperature = temperature
        self.system_prompt = system_prompt
        self.api_client = api_client

    def review_change(self, change, original_code: str = None) -> ReviewResult:
        """
        Review a code change.

        Args:
            change: CodeChange object from Executor Agent
            original_code: Optional original code for comparison

        Returns:
            ReviewResult with approval status and feedback
        """
        issues = []
        suggestions = []

        # Basic code quality checks
        new_code = change.new_content

        # Check for syntax errors (basic)
        syntax_issues = self._check_syntax(new_code, change.file_path)
        issues.extend(syntax_issues)

        # Check for code style
        style_issues = self._check_style(new_code)
        issues.extend(style_issues)

        # Check for security concerns
        security_issues = self._check_security(new_code)
        issues.extend(security_issues)

        # Generate suggestions
        suggestions = self._generate_suggestions(new_code, change.description)

        # Calculate score
        score = self._calculate_score(issues, len(new_code.split('\n')))

        # Determine approval
        approved = score >= 0.7 and not any(
            "security" in issue.lower() or "error" in issue.lower()
            for issue in issues
        )

        # Generate comments
        comments = self._generate_comments(change, issues, suggestions, approved)

        return ReviewResult(
            task_id=change.task_id,
            approved=approved,
            score=score,
            issues=issues,
            suggestions=suggestions,
            comments=comments
        )

    def _check_syntax(self, code: str, file_path: str) -> List[str]:
        """Check for basic syntax issues."""
        issues = []

        # Check for unmatched brackets
        brackets = {'(': ')', '[': ']', '{': '}'}
        stack = []

        for char in code:
            if char in brackets:
                stack.append(char)
            elif char in brackets.values():
                if not stack:
                    issues.append("Syntax: Unmatched closing bracket")
                else:
                    expected_open = [k for k, v in brackets.items() if v == char][0]
                    if stack[-1] != expected_open:
                        issues.append("Syntax: Mismatched brackets")
                    else:
                        stack.pop()

        if stack:
            issues.append("Syntax: Unmatched opening bracket(s)")

        return issues

    def _check_style(self, code: str) -> List[str]:
        """Check for code style issues."""
        issues = []
        lines = code.split('\n')

        for i, line in enumerate(lines):
            # Check line length
            if len(line) > 100:
                issues.append(f"Style: Line {i+1} exceeds 100 characters")

            # Check for trailing whitespace
            if line.rstrip() != line:
                issues.append(f"Style: Trailing whitespace on line {i+1}")

        return issues

    def _check_security(self, code: str) -> List[str]:
        """Check for potential security issues."""
        issues = []

        security_patterns = [
            ("password", "Potential hardcoded password"),
            ("api_key", "Potential hardcoded API key"),
            ("secret", "Potential hardcoded secret"),
            ("eval(", "Use of eval() can be dangerous"),
            ("exec(", "Use of exec() can be dangerous"),
        ]

        code_lower = code.lower()
        for pattern, message in security_patterns:
            if pattern in code_lower:
                issues.append(f"Security: {message}")

        return issues

    def _generate_suggestions(self, code: str, description: str) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []

        # Basic suggestions
        if "TODO" in code:
            suggestions.append("Consider resolving TODO comments before merging")

        if "print(" in code:
            suggestions.append("Consider using proper logging instead of print statements")

        return suggestions

    def _calculate_score(self, issues: List[str], line_count: int) -> float:
        """Calculate a quality score based on issues found."""
        if line_count == 0:
            return 1.0

        # Base score
        score = 1.0

        # Deduct for issues
        for issue in issues:
            if "Security" in issue:
                score -= 0.3
            elif "Syntax" in issue:
                score -= 0.2
            elif "Style" in issue:
                score -= 0.05

        return max(0.0, min(1.0, score))

    def _generate_comments(
        self,
        change,
        issues: List[str],
        suggestions: List[str],
        approved: bool
    ) -> str:
        """Generate review comments."""
        status = "✅ Approved" if approved else "❌ Changes Requested"

        comments = f"""
## Code Review: {change.file_path}

**Status**: {status}

**Task**: {change.description}

### Issues Found: {len(issues)}
"""
        for issue in issues:
            comments += f"- {issue}\n"

        comments += f"\n### Suggestions: {len(suggestions)}\n"
        for suggestion in suggestions:
            comments += f"- {suggestion}\n"

        return comments

    def batch_review(self, changes: list) -> Dict[str, ReviewResult]:
        """Review multiple code changes."""
        results = {}
        for change in changes:
            results[change.task_id] = self.review_change(change)
        return results
