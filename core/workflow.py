"""
Workflow Orchestrator - Coordinates the multi-agent workflow.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import yaml
import os
import logging

from agents.planner import PlannerAgent, RefactoringTask
from agents.executor import ExecutorAgent, CodeChange
from agents.reviewer import ReviewerAgent, ReviewResult


@dataclass
class WorkflowResult:
    """Result of a complete workflow run."""
    repo_path: str
    tasks_generated: int
    changes_made: int
    approved_changes: int
    tasks: List[RefactoringTask] = field(default_factory=list)
    changes: List[CodeChange] = field(default_factory=list)
    reviews: Dict[str, ReviewResult] = field(default_factory=dict)
    summary: str = ""


class WorkflowOrchestrator:
    """
    Main orchestrator that coordinates the Planner, Executor, and Reviewer agents.
    Implements the "Scan → Refactor → Verify" closed-loop workflow.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the workflow orchestrator.

        Args:
            config_path: Path to the configuration file
        """
        self.config = self._load_config(config_path)
        self._setup_logging()
        self._init_agents()

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _setup_logging(self):
        """Setup logging configuration."""
        log_config = self.config.get('logging', {})
        log_level = getattr(logging, log_config.get('level', 'INFO'))
        log_file = log_config.get('file', 'workflow.log')

        # Create logs directory if needed
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _init_agents(self):
        """Initialize all agents with configuration."""
        agent_configs = self.config.get('agents', {})

        # Initialize Planner Agent
        planner_config = agent_configs.get('planner', {})
        self.planner = PlannerAgent(
            model=planner_config.get('model', 'deepseek-chat'),
            temperature=planner_config.get('temperature', 0.7),
            system_prompt=planner_config.get('system_prompt', ''),
            api_client=None  # Would be initialized with actual API client
        )

        # Initialize Executor Agent
        executor_config = agent_configs.get('executor', {})
        self.executor = ExecutorAgent(
            model=executor_config.get('model', 'deepseek-coder'),
            temperature=executor_config.get('temperature', 0.3),
            system_prompt=executor_config.get('system_prompt', ''),
            api_client=None
        )

        # Initialize Reviewer Agent
        reviewer_config = agent_configs.get('reviewer', {})
        self.reviewer = ReviewerAgent(
            model=reviewer_config.get('model', 'deepseek-chat'),
            temperature=reviewer_config.get('temperature', 0.5),
            system_prompt=reviewer_config.get('system_prompt', ''),
            api_client=None
        )

        self.logger.info("All agents initialized successfully")

    def run(
        self,
        repo_path: str,
        focus_areas: Optional[List[str]] = None,
        max_tasks: int = 10,
        auto_pr: bool = False
    ) -> WorkflowResult:
        """
        Run the complete workflow on a repository.

        Args:
            repo_path: Path to the repository to analyze
            focus_areas: Optional list of focus areas (e.g., ["security", "performance"])
            max_tasks: Maximum number of tasks to generate
            auto_pr: Whether to automatically create PRs

        Returns:
            WorkflowResult containing all results
        """
        self.logger.info(f"Starting workflow for repository: {repo_path}")

        result = WorkflowResult(repo_path=repo_path)

        # Phase 1: Plan - Analyze repository and generate tasks
        self.logger.info("Phase 1: Planning - Analyzing repository...")
        analysis = self.planner.analyze_repository(repo_path)
        tasks = self.planner.prioritize_tasks(analysis["tasks"])[:max_tasks]
        result.tasks = tasks
        result.tasks_generated = len(tasks)
        self.logger.info(f"Generated {len(tasks)} refactoring tasks")

        # Phase 2: Execute - Generate code changes for each task
        self.logger.info("Phase 2: Executing - Generating code changes...")
        changes = []
        for task in tasks:
            change = self.executor.execute_task(task, repo_path)
            if change:
                changes.append(change)
        result.changes = changes
        result.changes_made = len(changes)
        self.logger.info(f"Generated {len(changes)} code changes")

        # Phase 3: Review - Review all generated changes
        self.logger.info("Phase 3: Reviewing - Checking code quality...")
        reviews = self.reviewer.batch_review(changes)
        result.reviews = reviews
        result.approved_changes = sum(1 for r in reviews.values() if r.approved)
        self.logger.info(f"Approved {result.approved_changes}/{len(changes)} changes")

        # Generate summary
        result.summary = self._generate_summary(result)

        return result

    def _generate_summary(self, result: WorkflowResult) -> str:
        """Generate a summary of the workflow run."""
        summary = f"""
Workflow Execution Summary
==========================
Repository: {result.repo_path}

Tasks Generated: {result.tasks_generated}
Changes Made: {result.changes_made}
Approved Changes: {result.approved_changes}

Approval Rate: {result.approved_changes / max(1, result.changes_made) * 100:.1f}%

Task Breakdown:
"""
        for task in result.tasks[:5]:  # Show first 5 tasks
            summary += f"  - [{task.priority}] {task.description[:50]}...\n"

        if len(result.tasks) > 5:
            summary += f"  ... and {len(result.tasks) - 5} more tasks\n"

        return summary

    def get_approved_changes(self, result: WorkflowResult) -> List[CodeChange]:
        """Get list of approved changes from a workflow result."""
        return [
            change for change in result.changes
            if result.reviews.get(change.task_id, ReviewResult("", False, 0, [], [], "")).approved
        ]

    def apply_approved_changes(self, result: WorkflowResult, dry_run: bool = True) -> int:
        """
        Apply all approved changes to the repository.

        Args:
            result: WorkflowResult from a previous run
            dry_run: If True, don't actually write changes

        Returns:
            Number of changes successfully applied
        """
        approved_changes = self.get_approved_changes(result)
        applied = 0

        for change in approved_changes:
            if self.executor.apply_change(change, result.repo_path, dry_run):
                applied += 1

        return applied
