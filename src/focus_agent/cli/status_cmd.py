"""Status command for Focus Agent.

Displays current project state, bottleneck, and statistics.
"""

from pathlib import Path

import click

from focus_agent.core.config import ConfigManager
from focus_agent.core.memory import MemoryManager
from focus_agent.utils.filesystem import get_personas_dir, list_persona_files
from focus_agent.utils.formatters import print_status, print_error, print_json
from focus_agent.utils.errors import FocusAgentError, NotInitializedError


@click.command()
@click.option(
    "--format", "-f",
    type=click.Choice(["rich", "json"]),
    default="rich",
    help="Output format."
)
def status(format: str) -> None:
    """Show current project state and bottleneck.

    Displays:

    \b
    - Project name and type
    - Current bottleneck (if identified)
    - Number of interactions
    - Active personas
    - Last activity timestamp

    Examples:

    \b
        focus status                 Rich terminal output
        focus status --format json   JSON for scripting
    """
    project_path = Path.cwd()

    try:
        # Load configuration
        config_manager = ConfigManager(project_path)
        config = config_manager.load()

        # Load memory for stats
        memory_manager = MemoryManager(project_path)
        memory = memory_manager.load()

        # Get persona names
        persona_files = list_persona_files(project_path)
        persona_names = [f.stem.replace("_", " ").title() for f in persona_files]

        if format == "json":
            data = {
                "project": {
                    "name": config.project.name,
                    "type": config.project.type.value,
                    "description": config.project.description,
                    "goals": config.project.goals,
                    "created_at": config.project.created_at.isoformat(),
                    "last_interaction_at": (
                        config.project.last_interaction_at.isoformat()
                        if config.project.last_interaction_at
                        else None
                    ),
                },
                "bottleneck": (
                    {
                        "description": config.current_bottleneck.description,
                        "identified_at": config.current_bottleneck.identified_at.isoformat(),
                        "status": config.current_bottleneck.status.value,
                    }
                    if config.current_bottleneck
                    else None
                ),
                "stats": {
                    "total_interactions": memory.total_count,
                    "active_interactions": len(memory.interactions),
                    "archived_files": len(memory.archived_files),
                },
                "personas": persona_names,
                "ai": {
                    "provider": config.ai_provider,
                    "model": config.ai_model,
                },
            }
            print_json(data)
        else:
            print_status(
                project=config.project,
                bottleneck=config.current_bottleneck,
                interaction_count=memory.total_count,
                personas=persona_names,
            )

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Failed to get status: {e}")
        raise SystemExit(1)
