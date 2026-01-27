"""Init command for Focus Agent.

Initializes Focus Agent in the current directory by creating
the .focus/ directory structure and configuration.
"""

import shutil
from pathlib import Path
from typing import Optional

import click

from focus_agent.models.project import ProjectType
from focus_agent.core.config import ConfigManager
from focus_agent.core.memory import MemoryManager
from focus_agent.utils.filesystem import (
    create_focus_directory,
    get_personas_dir,
    is_initialized,
)
from focus_agent.utils.formatters import print_success, print_error, print_info
from focus_agent.utils.errors import FocusAgentError


# Path to built-in personas (relative to package)
BUILTIN_PERSONAS_DIR = Path(__file__).parent.parent.parent.parent / "personas"


@click.command()
@click.option(
    "--name", "-n",
    type=str,
    help="Project name (defaults to directory name)."
)
@click.option(
    "--type", "-t",
    "project_type",
    type=click.Choice(["software", "business", "learning", "personal"]),
    default="software",
    help="Type of project."
)
@click.option(
    "--force", "-f",
    is_flag=True,
    help="Reinitialize if already initialized."
)
@click.option(
    "--api-key",
    type=str,
    envvar="OPENAI_API_KEY",
    help="API key for OpenAI/Anthropic (not needed for copilot)."
)
@click.option(
    "--provider",
    type=click.Choice(["openai", "anthropic", "copilot"]),
    default="copilot",
    help="AI provider to use. Copilot requires no API key."
)
def init(
    name: Optional[str],
    project_type: str,
    force: bool,
    api_key: Optional[str],
    provider: str,
) -> None:
    """Initialize Focus Agent in the current directory.

    Creates a .focus/ directory with:

    \b
    - config.yaml: Project configuration and settings
    - memory.json: Conversation history
    - personas/: Strategic advisor prompts

    Examples:

    \b
        focus init                           Use defaults
        focus init --name "My Project"       Specify project name
        focus init --type business           For business projects
        focus init --force                   Reinitialize existing

    After initialization, use `focus ask` to get your first recommendation.
    """
    project_path = Path.cwd()

    # Check if already initialized
    if is_initialized(project_path) and not force:
        print_error(
            "Focus Agent is already initialized in this directory.",
            suggestion="Use --force to reinitialize, or run `focus ask` to get started."
        )
        raise SystemExit(1)

    try:
        # Get project name
        if name is None:
            name = project_path.name

        # Validate we have an API key (not needed for copilot)
        if provider != "copilot":
            if api_key is None and provider == "openai":
                import os
                api_key = os.getenv("OPENAI_API_KEY")

            if api_key is None and provider == "anthropic":
                import os
                api_key = os.getenv("ANTHROPIC_API_KEY")

            if not api_key:
                print_error(
                    f"No API key found for {provider}.",
                    suggestion=(
                        f"Set the {'OPENAI_API_KEY' if provider == 'openai' else 'ANTHROPIC_API_KEY'} "
                        "environment variable, or use --api-key, or use --provider copilot."
                    )
                )
                raise SystemExit(1)
        else:
            # Copilot uses GitHub authentication, no API key needed
            print_info("Using GitHub Copilot (no API key required).")

        # Create directory structure
        print_info(f"Initializing Focus Agent in {project_path}...")
        create_focus_directory(project_path, force=force)

        # Copy built-in personas
        personas_dir = get_personas_dir(project_path)
        _copy_builtin_personas(personas_dir)

        # Determine default model based on provider
        if provider == "openai":
            default_model = "gpt-4"
        elif provider == "anthropic":
            default_model = "claude-3-sonnet-20240229"
        else:  # copilot
            default_model = "gpt-4o"

        # Create configuration
        config_manager = ConfigManager(project_path)
        config = config_manager.create_initial_config(
            name=name,
            project_type=ProjectType(project_type),
            ai_provider=provider,
            ai_model=default_model,
        )
        config_manager.save(config)

        # Create empty memory
        memory_manager = MemoryManager(project_path)
        memory = memory_manager.create_empty_memory()
        memory_manager.save(memory)

        # Success message
        print_success(f"Focus Agent initialized for '{name}'!")
        click.echo()
        click.echo("Next steps:")
        click.echo("  1. Run `focus ask \"What should I work on?\"` to get your first recommendation")
        click.echo("  2. Run `focus status` to see your project state")
        click.echo("  3. Run `focus persona list` to see available advisors")
        click.echo()
        click.echo("Configuration saved to .focus/config.yaml")

    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Initialization failed: {e}")
        raise SystemExit(1)


def _copy_builtin_personas(target_dir: Path) -> None:
    """Copy built-in persona files to the project.

    Args:
        target_dir: Target personas directory
    """
    # Look for personas in multiple locations
    search_paths = [
        BUILTIN_PERSONAS_DIR,
        Path(__file__).parent.parent.parent.parent / "personas",
        Path.cwd() / "personas",
    ]

    source_dir = None
    for path in search_paths:
        if path.is_dir() and list(path.glob("*.md")):
            source_dir = path
            break

    if source_dir is None:
        # No built-in personas found, create defaults
        _create_default_personas(target_dir)
        return

    # Copy persona files
    for persona_file in source_dir.glob("*.md"):
        target_file = target_dir / persona_file.name
        if not target_file.exists():
            shutil.copy2(persona_file, target_file)


def _create_default_personas(target_dir: Path) -> None:
    """Create minimal default persona files if built-ins not found.

    Args:
        target_dir: Target personas directory
    """
    # This is a fallback - actual personas should be in the package
    default_content = '''---
name: Strategic Advisor
type: builtin
expertise:
  - strategy
  - planning
  - prioritization
activation_keywords:
  - priority
  - focus
  - important
  - strategy
priority: high
description: General strategic advisor for prioritization and focus
---

You are a strategic advisor who helps identify the most important thing to work on.

Focus on:
1. Finding the single biggest constraint
2. Suggesting one clear action
3. Explaining why this matters
4. Giving a 2-4 week plan with measurable steps
5. Listing what NOT to do

Be direct and clear. No jargon.
'''
    (target_dir / "strategic_advisor.md").write_text(default_content, encoding="utf-8")
