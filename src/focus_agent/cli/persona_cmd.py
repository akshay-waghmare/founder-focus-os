"""Persona command group for Focus Agent.

Manages strategic advisor personas (add, list, remove).
"""

import shutil
from pathlib import Path
from typing import Optional

import click

from focus_agent.models.persona import Persona, PersonaType
from focus_agent.utils.filesystem import get_personas_dir, list_persona_files, is_initialized
from focus_agent.utils.formatters import print_success, print_error, print_info, print_json, console
from focus_agent.utils.errors import FocusAgentError, NotInitializedError, PersonaError

from rich.table import Table


@click.group()
def persona() -> None:
    """Manage strategic advisor personas.

    Personas are expert advisors that provide domain-specific guidance.
    Built-in personas include Game Theory, Growth Strategy, and StoryBrand.

    You can add custom personas with specialized expertise.

    Examples:

    \b
        focus persona list                List all personas
        focus persona add marketing       Add from marketing.md
        focus persona remove marketing    Remove custom persona
    """
    pass


@persona.command("list")
@click.option(
    "--format", "-f",
    type=click.Choice(["rich", "json"]),
    default="rich",
    help="Output format."
)
def list_personas(format: str) -> None:
    """List all available personas.

    Shows built-in and custom personas with their expertise areas
    and activation keywords.
    """
    project_path = Path.cwd()

    try:
        if not is_initialized(project_path):
            raise NotInitializedError()

        personas_dir = get_personas_dir(project_path)
        persona_files = list_persona_files(project_path)

        if not persona_files:
            print_info("No personas found. Check .focus/personas/ directory.")
            return

        personas = []
        for file_path in persona_files:
            try:
                p = Persona.from_markdown(file_path)
                personas.append(p)
            except Exception as e:
                # Skip invalid files but note them
                if format == "rich":
                    print_error(f"Could not load {file_path.name}: {e}")

        if format == "json":
            data = [
                {
                    "name": p.name,
                    "type": p.type.value,
                    "expertise": p.expertise,
                    "activation_keywords": p.activation_keywords,
                    "priority": p.priority.value,
                    "description": p.description,
                    "file": str(p.file_path),
                }
                for p in personas
            ]
            print_json({"personas": data})
        else:
            # Rich table output
            console.print()

            # Separate builtin and custom
            builtin = [p for p in personas if p.type == PersonaType.BUILTIN]
            custom = [p for p in personas if p.type == PersonaType.CUSTOM]

            if builtin:
                console.print("[bold]Built-in Personas[/bold]")
                _print_persona_table(builtin)

            if custom:
                console.print("\n[bold]Custom Personas[/bold]")
                _print_persona_table(custom)

            console.print(f"\n[dim]Total: {len(personas)} personas[/dim]")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)


def _print_persona_table(personas: list[Persona]) -> None:
    """Print a table of personas."""
    table = Table(show_header=True, header_style="bold")
    table.add_column("Name", style="cyan")
    table.add_column("Expertise", style="yellow")
    table.add_column("Keywords", style="green")
    table.add_column("Priority", style="magenta")

    for p in personas:
        table.add_row(
            p.name,
            ", ".join(p.expertise[:3]) + ("..." if len(p.expertise) > 3 else ""),
            ", ".join(p.activation_keywords[:3]) + ("..." if len(p.activation_keywords) > 3 else ""),
            p.priority.value,
        )

    console.print(table)


@persona.command("add")
@click.argument("name")
@click.option(
    "--file", "-f",
    "prompt_file",
    type=click.Path(exists=True, path_type=Path),
    help="Path to persona markdown file."
)
@click.option(
    "--priority", "-p",
    type=click.Choice(["high", "medium", "low"]),
    default="medium",
    help="Selection priority."
)
def add_persona(
    name: str,
    prompt_file: Optional[Path],
    priority: str,
) -> None:
    """Add a custom persona.

    The persona file should be a Markdown file with YAML frontmatter:

    \b
    ---
    name: Marketing Expert
    type: custom
    expertise: [marketing, branding, campaigns]
    activation_keywords: [marketing, brand, campaign, audience]
    priority: medium
    description: Expert in marketing strategy
    ---

    # Your persona prompt here...

    Examples:

    \b
        focus persona add marketing --file marketing.md
        focus persona add sales --file ~/prompts/sales.md --priority high
    """
    project_path = Path.cwd()

    try:
        if not is_initialized(project_path):
            raise NotInitializedError()

        personas_dir = get_personas_dir(project_path)

        # Determine source file
        if prompt_file is None:
            # Look for file matching name
            candidates = [
                Path(f"{name}.md"),
                Path(f"{name.lower()}.md"),
                Path(f"{name.replace(' ', '_').lower()}.md"),
            ]
            for candidate in candidates:
                if candidate.exists():
                    prompt_file = candidate
                    break

            if prompt_file is None:
                print_error(
                    f"No prompt file found for '{name}'.",
                    suggestion=f"Provide a file path: focus persona add {name} --file path/to/persona.md"
                )
                raise SystemExit(2)

        # Validate the persona file
        try:
            persona = Persona.from_markdown(prompt_file)
        except Exception as e:
            raise PersonaError(
                f"Invalid persona file: {e}",
                persona_name=name,
            )

        # Check for duplicates
        existing_names = {f.stem for f in list_persona_files(project_path)}
        target_name = prompt_file.stem

        if target_name in existing_names:
            print_error(
                f"Persona '{target_name}' already exists.",
                suggestion="Remove it first with `focus persona remove` or use a different name."
            )
            raise SystemExit(2)

        # Copy file to personas directory
        target_path = personas_dir / prompt_file.name
        shutil.copy2(prompt_file, target_path)

        print_success(f"Added persona: {persona.name}")
        click.echo(f"  Expertise: {', '.join(persona.expertise)}")
        click.echo(f"  Keywords: {', '.join(persona.activation_keywords[:5])}")
        click.echo(f"\nThis persona will now be considered for relevant questions.")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except PersonaError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(2)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)


@persona.command("remove")
@click.argument("name")
@click.option(
    "--force", "-f",
    is_flag=True,
    help="Remove without confirmation."
)
def remove_persona(name: str, force: bool) -> None:
    """Remove a custom persona.

    Built-in personas cannot be removed.

    Examples:

    \b
        focus persona remove marketing
        focus persona remove marketing --force
    """
    project_path = Path.cwd()

    try:
        if not is_initialized(project_path):
            raise NotInitializedError()

        personas_dir = get_personas_dir(project_path)

        # Find the persona file
        target_file = None
        for file_path in list_persona_files(project_path):
            try:
                p = Persona.from_markdown(file_path)
                if p.name.lower() == name.lower() or file_path.stem.lower() == name.lower():
                    target_file = file_path
                    persona = p
                    break
            except Exception:
                continue

        if target_file is None:
            print_error(
                f"Persona not found: {name}",
                suggestion="Run `focus persona list` to see available personas."
            )
            raise SystemExit(2)

        # Check if builtin
        if persona.type == PersonaType.BUILTIN:
            print_error(
                "Cannot remove built-in personas.",
                suggestion="Built-in personas are core to Focus Agent's functionality."
            )
            raise SystemExit(2)

        # Confirm removal
        if not force:
            if not click.confirm(f"Remove persona '{persona.name}'?"):
                click.echo("Cancelled.")
                return

        # Remove file
        target_file.unlink()
        print_success(f"Removed persona: {persona.name}")

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
