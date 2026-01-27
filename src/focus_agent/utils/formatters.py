"""Output formatting utilities for Focus Agent.

Provides rich terminal formatting for the 6-section recommendation output
and other CLI displays.
"""

from datetime import datetime
from typing import Optional

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from focus_agent.models.recommendation import Recommendation
from focus_agent.models.project import ProjectContext
from focus_agent.models.bottleneck import Bottleneck
from focus_agent.models.conversation import Interaction

# Shared console instance
console = Console()


def print_recommendation(recommendation: Recommendation, format: str = "rich") -> None:
    """Print a recommendation in the specified format.

    Args:
        recommendation: The recommendation to display
        format: Output format - "rich" (default), "plain", or "json"
    """
    if format == "json":
        print_json(recommendation.model_dump(mode="json"))
    elif format == "plain":
        print_recommendation_plain(recommendation)
    else:
        print_recommendation_rich(recommendation)


def print_recommendation_rich(recommendation: Recommendation) -> None:
    """Print a recommendation with rich terminal formatting.

    Args:
        recommendation: The recommendation to display
    """
    # Bottleneck section
    console.print()
    console.print(Panel(
        Text(recommendation.bottleneck, style="bold red"),
        title="[bold]🎯 Current Bottleneck[/bold]",
        border_style="red"
    ))

    # Focus section
    console.print(Panel(
        Text(recommendation.focus, style="bold green"),
        title="[bold]✅ Recommended Focus[/bold]",
        border_style="green"
    ))

    # Why section
    console.print(Panel(
        recommendation.why,
        title="[bold]💡 Why This Focus[/bold]",
        border_style="blue"
    ))

    # Plan section
    plan_table = Table(show_header=True, header_style="bold cyan")
    plan_table.add_column("#", style="dim", width=3)
    plan_table.add_column("Action", style="white")
    plan_table.add_column("Metric", style="yellow")
    plan_table.add_column("Target", style="green")
    plan_table.add_column("Deadline", style="magenta")

    for i, step in enumerate(recommendation.plan.steps, 1):
        plan_table.add_row(
            str(i),
            step.description,
            step.metric,
            str(step.target),
            str(step.deadline)
        )

    console.print(Panel(
        plan_table,
        title=f"[bold]📋 Plan ({recommendation.plan.duration_weeks} weeks)[/bold]",
        border_style="cyan"
    ))

    # Ignore list section
    ignore_text = Text()
    for item in recommendation.ignore_list:
        ignore_text.append("✗ ", style="red")
        ignore_text.append(item + "\n", style="dim")

    console.print(Panel(
        ignore_text,
        title="[bold]🚫 Ignore List[/bold]",
        border_style="yellow"
    ))

    # Direction section
    console.print(Panel(
        Text(recommendation.direction, style="bold italic"),
        title="[bold]🧭 Project Direction[/bold]",
        border_style="magenta"
    ))

    # Footer with metadata
    if recommendation.personas_used:
        console.print(
            f"\n[dim]Advisors: {', '.join(recommendation.personas_used)}[/dim]"
        )
    console.print(f"[dim]Generated: {recommendation.generated_at.strftime('%Y-%m-%d %H:%M')}[/dim]")
    console.print()


def print_recommendation_plain(recommendation: Recommendation) -> None:
    """Print a recommendation in plain text format (for piping).

    Args:
        recommendation: The recommendation to display
    """
    print(recommendation.to_display_text())


def print_status(
    project: ProjectContext,
    bottleneck: Optional[Bottleneck] = None,
    interaction_count: int = 0,
    personas: Optional[list[str]] = None
) -> None:
    """Print the current project status.

    Args:
        project: Current project context
        bottleneck: Current bottleneck (if any)
        interaction_count: Number of interactions in memory
        personas: List of active persona names
    """
    console.print()

    # Project info
    console.print(Panel(
        f"[bold]{project.name}[/bold]\n"
        f"[dim]Type: {project.type.value}[/dim]",
        title="[bold]📁 Project[/bold]",
        border_style="blue"
    ))

    # Current bottleneck
    if bottleneck:
        console.print(Panel(
            f"[bold red]{bottleneck.description}[/bold red]\n"
            f"[dim]Identified: {bottleneck.identified_at.strftime('%Y-%m-%d')} | "
            f"Last validated: {bottleneck.last_validated_at.strftime('%Y-%m-%d')}[/dim]",
            title="[bold]🎯 Current Bottleneck[/bold]",
            border_style="red"
        ))
    else:
        console.print(Panel(
            "[dim]No bottleneck identified yet. Run `focus ask` to get started.[/dim]",
            title="[bold]🎯 Current Bottleneck[/bold]",
            border_style="dim"
        ))

    # Stats table
    stats_table = Table(show_header=False, box=None)
    stats_table.add_column("Stat", style="dim")
    stats_table.add_column("Value", style="bold")

    stats_table.add_row("Interactions", str(interaction_count))
    stats_table.add_row("Active Personas", str(len(personas or [])))
    if project.last_interaction_at:
        stats_table.add_row(
            "Last Activity",
            project.last_interaction_at.strftime("%Y-%m-%d %H:%M")
        )

    console.print(Panel(stats_table, title="[bold]📊 Stats[/bold]", border_style="cyan"))

    # Active personas
    if personas:
        persona_text = ", ".join(personas)
        console.print(f"\n[dim]Active personas: {persona_text}[/dim]")

    console.print()


def print_history(
    interactions: list[Interaction],
    full: bool = False,
    format: str = "rich"
) -> None:
    """Print interaction history.

    Args:
        interactions: List of interactions to display
        full: Whether to show full recommendations
        format: Output format - "rich", "plain", or "json"
    """
    if format == "json":
        import json
        data = [i.model_dump(mode="json") for i in interactions]
        console.print_json(json.dumps(data, indent=2, default=str))
        return

    if not interactions:
        console.print("[dim]No history yet. Run `focus ask` to start.[/dim]")
        return

    console.print()

    if full:
        for interaction in interactions:
            print_interaction_full(interaction)
    else:
        table = Table(show_header=True, header_style="bold")
        table.add_column("Date", style="dim", width=12)
        table.add_column("Question", style="white", max_width=40)
        table.add_column("Bottleneck", style="red", max_width=30)
        table.add_column("Outcome", style="green", width=10)

        for interaction in interactions:
            outcome_status = "✓" if interaction.outcome else "–"
            table.add_row(
                interaction.timestamp.strftime("%Y-%m-%d"),
                _truncate(interaction.user_question, 40),
                _truncate(interaction.bottleneck.description, 30),
                outcome_status
            )

        console.print(table)

    console.print()


def print_interaction_full(interaction: Interaction) -> None:
    """Print a full interaction with recommendation.

    Args:
        interaction: The interaction to display
    """
    console.print(Panel(
        f"[bold]Q: {interaction.user_question}[/bold]\n"
        f"[dim]{interaction.timestamp.strftime('%Y-%m-%d %H:%M')}[/dim]",
        border_style="blue"
    ))
    print_recommendation_rich(interaction.recommendation)

    if interaction.outcome:
        console.print(Panel(
            f"[bold green]Outcome:[/bold green] {interaction.outcome.summary}",
            border_style="green"
        ))


def print_success(message: str) -> None:
    """Print a success message.

    Args:
        message: Success message to display
    """
    console.print(f"[bold green]✓[/bold green] {message}")


def print_error(message: str, suggestion: Optional[str] = None) -> None:
    """Print an error message.

    Args:
        message: Error message to display
        suggestion: Optional suggestion for fixing the error
    """
    console.print(f"[bold red]✗[/bold red] {message}")
    if suggestion:
        console.print(f"\n[yellow]Suggestion:[/yellow] {suggestion}")


def print_warning(message: str) -> None:
    """Print a warning message.

    Args:
        message: Warning message to display
    """
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")


def print_info(message: str) -> None:
    """Print an info message.

    Args:
        message: Info message to display
    """
    console.print(f"[bold blue]ℹ[/bold blue] {message}")


def print_json(data: dict) -> None:
    """Print data as formatted JSON.

    Args:
        data: Data to print as JSON
    """
    import json
    console.print_json(json.dumps(data, indent=2, default=str))


def _truncate(text: str, max_length: int) -> str:
    """Truncate text to max length with ellipsis.

    Args:
        text: Text to truncate
        max_length: Maximum length

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
