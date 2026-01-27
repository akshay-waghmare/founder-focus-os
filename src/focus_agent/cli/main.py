"""Main CLI entry point for Focus Agent.

Provides the `focus` command group with all subcommands.
"""

import click

from focus_agent import __version__


# Create the main command group
@click.group(invoke_without_command=True)
@click.option(
    "--version", "-v",
    is_flag=True,
    help="Show version information."
)
@click.pass_context
def cli(ctx: click.Context, version: bool) -> None:
    """Focus Agent - Identify bottlenecks and decide what to work on.

    A CLI tool that helps you reduce project overwhelm by identifying
    the single constraint blocking progress and providing clear,
    actionable recommendations.

    Run `focus init` to get started, then use `focus ask` to get
    recommendations.

    Examples:

        focus init                    Initialize in current directory

        focus ask "What should I      Get a focused recommendation
        work on today?"

        focus status                  Show current project state

        focus history                 View past interactions

        focus report "Shipped it"     Log outcome for feedback loop
    """
    if version:
        click.echo(f"Focus Agent v{__version__}")
        ctx.exit(0)

    # If no subcommand, show help
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


# Import and register subcommands
# These are imported here to avoid circular imports and allow lazy loading

def register_commands() -> None:
    """Register all CLI subcommands."""
    from focus_agent.cli.init_cmd import init
    from focus_agent.cli.ask_cmd import ask
    from focus_agent.cli.status_cmd import status
    from focus_agent.cli.history_cmd import history
    from focus_agent.cli.report_cmd import report
    from focus_agent.cli.persona_cmd import persona
    from focus_agent.cli.rollback_cmd import rollback

    cli.add_command(init)
    cli.add_command(ask)
    cli.add_command(status)
    cli.add_command(history)
    cli.add_command(report)
    cli.add_command(persona)
    cli.add_command(rollback)


# Register commands on import
register_commands()


def main() -> None:
    """Entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
