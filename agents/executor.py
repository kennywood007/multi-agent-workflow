"""
Executor Agent - Generates refactoring code based on task descriptions.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import os


@dataclass
class CodeChange:
    """Represents a code change."""
    file_path: str
    original_content: str
    new_content: str
    description: str
    task_id: str


class ExecutorAgent:
    """
    Executor Agent generates refactoring code based on task descriptions
    from the Planner Agent.
    """

    def __init__(self, model: str, temperature: float, system_prompt: str, api_client=None):
        self.model = model
        self.temperature = temperature
        self.system_prompt = system_prompt
        self.api_client = api_client

    def execute_task(self, task, repo_path: str) -> Optional[CodeChange]:
        """
        Execute a refactoring task and generate code changes.

        Args:
            task: RefactoringTask from Planner Agent
            repo_path: Path to the repository root

        Returns:
            CodeChange object with the proposed changes
        """
        full_path = os.path.join(repo_path, task.file_path)

        if not os.path.exists(full_path):
            return None

        # Read original content
        with open(full_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        # Generate refactored content
        # In production, this would use the LLM for intelligent code generation
        new_content = self._generate_refactored_code(
            original_content,
            task.description,
            task.category
        )

        return CodeChange(
            file_path=task.file_path,
            original_content=original_content,
            new_content=new_content,
            description=task.description,
            task_id=task.id
        )

    def _generate_refactored_code(
        self,
        original_code: str,
        task_description: str,
        category: str
    ) -> str:
        """
        Generate refactored code based on the task description.
        In production, this would call the LLM API.
        """
        # Placeholder implementation
        # In production, this would use the LLM to intelligently refactor

        lines = original_code.split('\n')

        # Add docstring if missing
        if category == "maintainability" and "docstring" in task_description.lower():
            if not lines[0].strip().startswith('"""'):
                docstring = f'"""\n{task_description}\n"""\n'
                return docstring + original_code

        # Add type hints placeholder
        if category == "maintainability" and "type hint" in task_description.lower():
            # This would be LLM-powered in production
            pass

        return original_code

    def apply_change(self, change: CodeChange, repo_path: str, dry_run: bool = True) -> bool:
        """
        Apply a code change to the repository.

        Args:
            change: CodeChange object
            repo_path: Path to the repository root
            dry_run: If True, don't actually write changes

        Returns:
            True if successful, False otherwise
        """
        full_path = os.path.join(repo_path, change.file_path)

        if dry_run:
            print(f"[DRY RUN] Would write to {full_path}")
            print(f"Changes: {change.description}")
            return True

        try:
            # Create backup
            backup_path = full_path + '.bak'
            with open(full_path, 'r', encoding='utf-8') as f:
                with open(backup_path, 'w', encoding='utf-8') as bf:
                    bf.write(f.read())

            # Write new content
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(change.new_content)

            return True
        except Exception as e:
            print(f"Error applying change: {e}")
            return False

    def generate_pr_description(self, changes: list) -> str:
        """Generate a PR description for a set of changes."""
        description = "# Refactoring Changes\n\n"
        description += "## Summary\n"
        description += f"This PR contains {len(changes)} refactoring changes.\n\n"
        description += "## Changes\n"

        for change in changes:
            description += f"- **{change.file_path}**: {change.description}\n"

        description += "\n## Testing\n"
        description += "- [ ] All existing tests pass\n"
        description += "- [ ] New tests added for new functionality\n"

        return description
