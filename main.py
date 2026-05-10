#!/usr/bin/env python3
"""
Multi-Agent Development Workflow System
Entry point for running the workflow.
"""

import argparse
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.workflow import WorkflowOrchestrator


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Development Workflow System"
    )
    parser.add_argument(
        "--repo",
        type=str,
        required=True,
        help="Path to the repository to analyze"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--max-tasks",
        type=int,
        default=10,
        help="Maximum number of tasks to generate"
    )
    parser.add_argument(
        "--focus",
        type=str,
        nargs="+",
        choices=["security", "performance", "maintainability", "style"],
        help="Focus areas for analysis"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Don't apply changes, just show what would be done"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply approved changes to the repository"
    )

    args = parser.parse_args()

    # Validate repository path
    if not os.path.isdir(args.repo):
        print(f"Error: Repository path does not exist: {args.repo}")
        sys.exit(1)

    # Initialize workflow
    print("=" * 60)
    print("Multi-Agent Development Workflow System")
    print("=" * 60)
    print(f"\nRepository: {args.repo}")
    print(f"Max Tasks: {args.max_tasks}")
    if args.focus:
        print(f"Focus Areas: {', '.join(args.focus)}")
    print()

    try:
        workflow = WorkflowOrchestrator(config_path=args.config)
        result = workflow.run(
            repo_path=args.repo,
            focus_areas=args.focus,
            max_tasks=args.max_tasks
        )

        # Print results
        print(result.summary)

        # Show review details
        print("\nReview Details:")
        print("-" * 40)
        for task_id, review in result.reviews.items():
            status = "✅ Approved" if review.approved else "❌ Changes Needed"
            print(f"\n{task_id}: {status}")
            print(f"  Score: {review.score:.2f}")
            if review.issues:
                print(f"  Issues: {len(review.issues)}")
            if review.suggestions:
                print(f"  Suggestions: {len(review.suggestions)}")

        # Apply changes if requested
        if args.apply:
            print("\n" + "=" * 60)
            print("Applying approved changes...")
            applied = workflow.apply_approved_changes(result, dry_run=args.dry_run)
            print(f"Applied {applied} changes")
        elif args.dry_run:
            print("\n" + "=" * 60)
            print("Dry run - showing what would be applied:")
            workflow.apply_approved_changes(result, dry_run=True)

        print("\n" + "=" * 60)
        print("Workflow completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
