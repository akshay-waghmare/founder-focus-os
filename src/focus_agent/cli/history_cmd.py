"""History command for Focus Agent.

Displays past interactions and recommendations.
"""

from pathlib import Path
from typing import Optional

import click

from focus_agent.core.memory import MemoryManager
from focus_agent.utils.formatters import print_history, print_error, print_info
from focus_agent.utils.errors import FocusAgentError, NotInitializedError


@click.command()
@click.option(
    "--limit", "-l",
    type=int,
    default=10,
    help="Number of interactions to show."
)
@click.option(
    "--full",
    is_flag=True,
    help="Show full recommendations (not just summaries)."
)
@click.option(
    "--format", "-f",
    type=click.Choice(["rich", "plain", "json"]),
    default="rich",
    help="Output format."
)
def history(limit: int, full: bool, format: str) -> None:
    """View past interactions and recommendations.

    Shows a chronological list of your questions, identified bottlenecks,
    and whether outcomes were reported.

    Examples:

    \b
        focus history                Show last 10 interactions
        focus history --limit 5      Show last 5 only
        focus history --full         Show complete recommendations
        focus history --format json  JSON output for scripting
    """
    project_path = Path.cwd()

    try:
        # Load memory
        memory_manager = MemoryManager(project_path)
        memory = memory_manager.load()

        # Get interactions
        interactions = memory.get_recent(limit)

        if not interactions:
            print_info("No history yet. Run `focus ask` to get started.")
            return

        # Display
        print_history(interactions, full=full, format=format)

        # Show stats
        if format == "rich":
            total = memory.total_count
            with_outcomes = sum(1 for i in interactions if i.outcome)
            click.echo(f"\n[dim]Showing {len(interactions)} of {total} total interactions. "
                      f"{with_outcomes} have reported outcomes.[/dim]")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Failed to get history: {e}")
        raise SystemExit(1)
