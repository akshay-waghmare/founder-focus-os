"""Report command for Focus Agent.

Logs outcomes and metric changes to inform future recommendations.
"""

from pathlib import Path
from typing import Optional

import click

from focus_agent.core.config import ConfigManager
from focus_agent.core.memory import MemoryManager
from focus_agent.models.bottleneck import BottleneckStatus
from focus_agent.utils.formatters import print_success, print_error, print_info, print_warning
from focus_agent.utils.errors import FocusAgentError, NotInitializedError, MemoryError


@click.command()
@click.argument("summary")
@click.option(
    "--metric", "-m",
    type=str,
    multiple=True,
    help="Metric update in format 'name=value' (can be repeated)."
)
@click.option(
    "--resolved",
    is_flag=True,
    help="Mark current bottleneck as resolved."
)
@click.option(
    "--notes", "-n",
    type=str,
    help="Additional notes or learnings."
)
def report(
    summary: str,
    metric: tuple[str, ...],
    resolved: bool,
    notes: Optional[str],
) -> None:
    """Report the outcome of your last recommendation.

    Logs what happened after following the recommendation. This helps
    the agent learn and provide better future guidance.

    Examples:

    \b
        focus report "Shipped the signup flow"
        focus report "Conversion improved" --metric conversion_rate=45
        focus report "Problem solved" --resolved
        focus report "Tried it, didn't work" --notes "Users still confused"

    Multiple metrics can be reported:

    \b
        focus report "Good progress" -m signup_rate=60 -m activation=40
    """
    project_path = Path.cwd()

    try:
        # Load memory
        memory_manager = MemoryManager(project_path)
        memory = memory_manager.load()

        # Parse metric updates
        metric_changes = {}
        for m in metric:
            if "=" not in m:
                print_error(
                    f"Invalid metric format: {m}",
                    suggestion="Use format: metric_name=value (e.g., conversion_rate=45)"
                )
                raise SystemExit(2)

            name, value_str = m.split("=", 1)
            try:
                metric_changes[name.strip()] = float(value_str.strip())
            except ValueError:
                print_error(f"Invalid metric value: {value_str}")
                raise SystemExit(2)

        # Add outcome to most recent interaction
        try:
            outcome = memory_manager.add_outcome(
                summary=summary,
                metric_changes=metric_changes,
                bottleneck_resolved=resolved,
                notes=notes,
            )
        except MemoryError as e:
            print_error(e.message, suggestion=e.suggestion)
            raise SystemExit(1)

        # If bottleneck resolved, update config
        if resolved:
            config_manager = ConfigManager(project_path)
            config = config_manager.load()

            if config.current_bottleneck:
                config.current_bottleneck.resolve()
                config.current_bottleneck = None  # Clear for next identification
                config_manager.save()
                print_info("Bottleneck marked as resolved. Next `focus ask` will identify a new one.")

        # Success message
        print_success("Outcome recorded!")

        if metric_changes:
            click.echo("\nMetrics updated:")
            for name, value in metric_changes.items():
                click.echo(f"  • {name}: {value}")

        if notes:
            click.echo(f"\nNotes saved: {notes[:100]}...")

        click.echo("\nThis feedback will improve future recommendations.")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Failed to report outcome: {e}")
        raise SystemExit(1)
