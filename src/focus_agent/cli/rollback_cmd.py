"""Rollback command for Focus Agent.

View and restore past project states from checkpoints.
"""

import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import click

from focus_agent.core.memory import MemoryManager
from focus_agent.utils.formatters import print_success, print_error, print_info, print_warning, console
from focus_agent.utils.errors import FocusAgentError, NotInitializedError, RollbackError

from rich.table import Table


@click.command()
@click.argument("timeframe", required=False)
@click.option(
    "--apply",
    is_flag=True,
    help="Actually restore the state (default is preview only)."
)
@click.option(
    "--format", "-f",
    type=click.Choice(["rich", "json"]),
    default="rich",
    help="Output format."
)
def rollback(
    timeframe: Optional[str],
    apply: bool,
    format: str,
) -> None:
    """View or restore past project states.

    Without arguments, lists available checkpoints. With a timeframe,
    shows the state at that time (or restores it with --apply).

    Timeframe formats:

    \b
        2w, 2 weeks        Two weeks ago
        5d, 5 days         Five days ago
        2026-01-20         Specific date
        1 week ago         Natural language

    Examples:

    \b
        focus rollback                    List checkpoints
        focus rollback 2w                 Preview 2 weeks ago
        focus rollback 2w --apply         Restore to 2 weeks ago
        focus rollback 2026-01-20         Preview specific date
    """
    project_path = Path.cwd()

    try:
        memory_manager = MemoryManager(project_path)
        memory_manager.ensure_initialized()

        # If no timeframe, list available checkpoints
        if timeframe is None:
            _list_checkpoints(memory_manager, format)
            return

        # Parse timeframe
        target_date = _parse_timeframe(timeframe)
        if target_date is None:
            raise RollbackError(
                f"Could not parse timeframe: {timeframe}",
                timeframe=timeframe,
            )

        # Find nearest checkpoint
        checkpoints = memory_manager.get_checkpoints()
        if not checkpoints:
            print_info("No checkpoints available yet.")
            print_info("Checkpoints are created automatically every 10 interactions.")
            return

        nearest = _find_nearest_checkpoint(checkpoints, target_date)
        if nearest is None:
            print_error(
                f"No checkpoint found near {target_date.date()}",
                suggestion="Run `focus rollback` to see available checkpoints."
            )
            raise SystemExit(2)

        # Load checkpoint data
        checkpoint_data = memory_manager.load_checkpoint(nearest)

        # Preview the state
        _preview_checkpoint(checkpoint_data, nearest, format)

        if apply:
            # Warn before destructive operation
            if not click.confirm("\n⚠️  This will restore your project to this state. Continue?"):
                click.echo("Cancelled.")
                return

            # For now, just show what would happen
            # Full implementation would restore config.yaml and memory.json
            print_warning("Rollback apply is not fully implemented yet.")
            print_info(f"Would restore state from: {nearest.name}")
        else:
            click.echo("\nTo restore this state, run:")
            click.echo(f"  focus rollback {timeframe} --apply")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except RollbackError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(2)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Rollback failed: {e}")
        raise SystemExit(1)


def _list_checkpoints(memory_manager: MemoryManager, format: str) -> None:
    """List available checkpoints."""
    checkpoints = memory_manager.get_checkpoints()

    if not checkpoints:
        print_info("No checkpoints available yet.")
        print_info("Checkpoints are created automatically every 10 interactions.")
        return

    if format == "json":
        import json
        data = [
            {
                "file": str(cp),
                "date": cp.stem,
            }
            for cp in checkpoints
        ]
        console.print_json(json.dumps(data))
    else:
        console.print("\n[bold]Available Checkpoints[/bold]\n")

        table = Table(show_header=True, header_style="bold")
        table.add_column("Date", style="cyan")
        table.add_column("File", style="dim")

        for cp in checkpoints[:10]:  # Show last 10
            table.add_row(cp.stem, cp.name)

        console.print(table)

        if len(checkpoints) > 10:
            console.print(f"\n[dim]...and {len(checkpoints) - 10} more[/dim]")


def _parse_timeframe(timeframe: str) -> Optional[datetime]:
    """Parse a timeframe specification into a datetime.

    Supports:
    - Relative: "2w", "2 weeks", "5d", "5 days", "1 week ago"
    - Absolute: "2026-01-20"

    Returns:
        Parsed datetime, or None if unparseable
    """
    timeframe = timeframe.strip().lower()

    # Try absolute date first
    try:
        return datetime.fromisoformat(timeframe)
    except ValueError:
        pass

    # Relative patterns
    patterns = [
        (r"(\d+)\s*w(?:eeks?)?", lambda m: timedelta(weeks=int(m.group(1)))),
        (r"(\d+)\s*d(?:ays?)?", lambda m: timedelta(days=int(m.group(1)))),
        (r"(\d+)\s*weeks?\s+ago", lambda m: timedelta(weeks=int(m.group(1)))),
        (r"(\d+)\s*days?\s+ago", lambda m: timedelta(days=int(m.group(1)))),
    ]

    for pattern, delta_func in patterns:
        match = re.match(pattern, timeframe)
        if match:
            delta = delta_func(match)
            return datetime.now() - delta

    return None


def _find_nearest_checkpoint(
    checkpoints: list[Path],
    target_date: datetime,
) -> Optional[Path]:
    """Find the checkpoint nearest to the target date.

    Args:
        checkpoints: List of checkpoint file paths
        target_date: Target datetime

    Returns:
        Nearest checkpoint path, or None
    """
    if not checkpoints:
        return None

    target = target_date.date()

    # Parse checkpoint dates and find nearest
    nearest = None
    min_diff = None

    for cp in checkpoints:
        try:
            # Checkpoint names are like "2026-01-20.json"
            cp_date = datetime.strptime(cp.stem, "%Y-%m-%d").date()
            diff = abs((cp_date - target).days)

            if min_diff is None or diff < min_diff:
                min_diff = diff
                nearest = cp
        except ValueError:
            continue

    return nearest


def _preview_checkpoint(data: dict, checkpoint_path: Path, format: str) -> None:
    """Preview checkpoint data."""
    if format == "json":
        import json
        console.print_json(json.dumps(data))
    else:
        console.print(f"\n[bold]Checkpoint: {checkpoint_path.stem}[/bold]")
        console.print(f"[dim]Created: {data.get('timestamp', 'Unknown')}[/dim]")
        console.print(f"[dim]Interactions at this point: {data.get('total_interactions', 'Unknown')}[/dim]")

        recent = data.get("recent_interactions", [])
        if recent:
            console.print("\n[bold]Recent activity at this checkpoint:[/bold]")
            for item in recent[:5]:
                console.print(f"  • {item.get('bottleneck', 'N/A')[:60]}...")
