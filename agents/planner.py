"""
Planner Agent - Analyzes code repositories and generates refactoring task lists.
"""

from typing import List, Dict, Any
from dataclasses import dataclass
import os


@dataclass
class RefactoringTask:
    """Represents a refactoring task."""
    id: str
    description: str
    priority: str  # "high", "medium", "low"
    file_path: str
    category: str  # "security", "performance", "maintainability", "style"
    estimated_effort: str


class PlannerAgent:
    """
    Planner Agent analyzes code repositories to identify technical debt
    and generate prioritized refactoring task lists.
    """

    def __init__(self, model: str, temperature: float, system_prompt: str, api_client=None):
        self.model = model
        self.temperature = temperature
        self.system_prompt = system_prompt
        self.api_client = api_client

    def analyze_repository(self, repo_path: str) -> Dict[str, Any]:
        """
        Analyze a code repository and identify areas for improvement.

        Args:
            repo_path: Path to the repository root

        Returns:
            Dictionary containing analysis results and task list
        """
        analysis_result = {
            "repo_path": repo_path,
            "total_files": 0,
            "issues_found": 0,
            "tasks": [],
            "summary": ""
        }

        # Scan repository structure
        code_files = self._scan_code_files(repo_path)
        analysis_result["total_files"] = len(code_files)

        # Analyze each file for potential issues
        for file_path in code_files:
            issues = self._analyze_file(file_path)
            for issue in issues:
                task = RefactoringTask(
                    id=f"task-{len(analysis_result['tasks']) + 1}",
                    description=issue["description"],
                    priority=issue["priority"],
                    file_path=file_path,
                    category=issue["category"],
                    estimated_effort=issue.get("effort", "medium")
                )
                analysis_result["tasks"].append(task)
                analysis_result["issues_found"] += 1

        # Generate summary
        analysis_result["summary"] = self._generate_summary(analysis_result)

        return analysis_result

    def _scan_code_files(self, repo_path: str) -> List[str]:
        """Scan repository for code files."""
        code_extensions = {'.py', '.js', '.ts', '.java', '.go', '.rs', '.cpp', '.c', '.h'}
        code_files = []

        for root, dirs, files in os.walk(repo_path):
            # Skip common non-source directories
            dirs[:] = [d for d in dirs if d not in {'node_modules', '.git', '__pycache__', 'venv', 'build'}]

            for file in files:
                if any(file.endswith(ext) for ext in code_extensions):
                    code_files.append(os.path.join(root, file))

        return code_files

    def _analyze_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Analyze a single file for potential issues.
        In production, this would use the LLM for intelligent analysis.
        """
        issues = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')

            # Basic static analysis checks
            # In production, these would be LLM-powered analyses

            # Check for long functions
            if len(lines) > 100:
                issues.append({
                    "description": f"File is too long ({len(lines)} lines). Consider splitting into smaller modules.",
                    "priority": "medium",
                    "category": "maintainability",
                    "effort": "medium"
                })

            # Check for TODO/FIXME comments
            for i, line in enumerate(lines):
                if 'TODO' in line or 'FIXME' in line:
                    issues.append({
                        "description": f"Unresolved TODO/FIXME at line {i+1}: {line.strip()}",
                        "priority": "low",
                        "category": "maintainability",
                        "effort": "low"
                    })

        except Exception as e:
            issues.append({
                "description": f"Could not analyze file: {str(e)}",
                "priority": "low",
                "category": "style",
                "effort": "low"
            })

        return issues

    def _generate_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate a summary of the analysis results."""
        total_tasks = len(analysis["tasks"])
        high_priority = sum(1 for t in analysis["tasks"] if t.priority == "high")
        medium_priority = sum(1 for t in analysis["tasks"] if t.priority == "medium")

        summary = f"""
Repository Analysis Summary
===========================
Total files analyzed: {analysis["total_files"]}
Total issues found: {analysis["issues_found"]}

Task Breakdown:
- High priority: {high_priority}
- Medium priority: {medium_priority}
- Low priority: {total_tasks - high_priority - medium_priority}

Recommended Actions:
1. Address high-priority security and performance issues first
2. Review and implement medium-priority refactoring suggestions
3. Schedule time for low-priority improvements
"""
        return summary

    def prioritize_tasks(self, tasks: List[RefactoringTask]) -> List[RefactoringTask]:
        """Sort tasks by priority."""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        return sorted(tasks, key=lambda t: priority_order.get(t.priority, 3))
