"""Ask command for Focus Agent.

Gets focused recommendations by querying AI with persona synthesis.
"""

from pathlib import Path
from typing import Optional

import click

from focus_agent.core.config import ConfigManager
from focus_agent.core.memory import MemoryManager
from focus_agent.core.validator import validate_recommendation
from focus_agent.ai.client import get_ai_client, Message
from focus_agent.ai.prompts import (
    build_system_message,
    build_user_message,
    build_correction_message,
    load_builtin_personas,
    select_personas_for_question,
)
from focus_agent.ai.parser import parse_recommendation
from focus_agent.models.bottleneck import Bottleneck
from focus_agent.utils.filesystem import get_personas_dir
from focus_agent.utils.formatters import (
    print_recommendation,
    print_error,
    print_warning,
    print_info,
)
from focus_agent.utils.errors import (
    FocusAgentError,
    NotInitializedError,
    AIClientError,
    ValidationError,
)


MAX_REGENERATION_ATTEMPTS = 2


@click.command()
@click.argument("question")
@click.option(
    "--format", "-f",
    type=click.Choice(["rich", "plain", "json"]),
    default="rich",
    help="Output format."
)
@click.option(
    "--personas", "-p",
    type=str,
    multiple=True,
    help="Specific personas to use (can be repeated)."
)
@click.option(
    "--no-validation",
    is_flag=True,
    help="Skip constitutional validation (for debugging)."
)
def ask(
    question: str,
    format: str,
    personas: tuple[str, ...],
    no_validation: bool,
) -> None:
    """Get a focused recommendation for your question.

    Analyzes your question, identifies the bottleneck, and provides
    a clear recommendation following the 6-section format.

    Examples:

    \b
        focus ask "What should I work on today?"
        focus ask "How do I increase user activation?"
        focus ask "Should I build feature X or Y?" --format json

    The recommendation includes:

    \b
    - Current Bottleneck: The single constraint
    - Recommended Focus: One clear action
    - Why This Focus: The reasoning
    - Plan: 2-4 week steps with metrics
    - Ignore List: What NOT to do
    - Project Direction: One-sentence compass
    """
    project_path = Path.cwd()

    try:
        # Load configuration
        config_manager = ConfigManager(project_path)
        config = config_manager.load()

        # Load memory for context
        memory_manager = MemoryManager(project_path)
        memory = memory_manager.load()

        # Load personas
        personas_dir = get_personas_dir(project_path)
        available_personas = load_builtin_personas(personas_dir)

        # Select personas based on question or user override
        if personas:
            # Use specified personas
            selected = [p for p in available_personas if p.name in personas]
            if not selected:
                print_warning(f"No matching personas found for: {', '.join(personas)}")
                selected = available_personas[:2]  # Fall back to first 2
        else:
            # Auto-select based on question
            selected = select_personas_for_question(question, available_personas)

        if not selected:
            selected = available_personas[:2]  # Ensure at least some personas

        print_info(f"Consulting: {', '.join(p.name for p in selected)}...")

        # Build messages
        system_message = build_system_message(selected)
        user_message = build_user_message(
            question=question,
            project_name=config.project.name if config.project else None,
            project_type=config.project.type if config.project else None,
            project_description=config.project.description if config.project else None,
            current_bottleneck=config.current_bottleneck,
            recent_interactions=memory.get_recent(5),
        )

        # Get AI client
        ai_client = get_ai_client(
            provider=config.ai_provider,
            model=config.ai_model,
        )

        # Generate recommendation with retry loop
        messages = [system_message, user_message]
        recommendation = None
        last_errors: list[str] = []

        for attempt in range(MAX_REGENERATION_ATTEMPTS + 1):
            try:
                # Call AI
                response = ai_client.generate(messages)

                # Parse response
                recommendation = parse_recommendation(response)
                recommendation.personas_used = [p.name for p in selected]

                # Validate unless disabled
                if not no_validation:
                    result = validate_recommendation(recommendation, strict=False)

                    if not result.valid:
                        last_errors = result.errors
                        if attempt < MAX_REGENERATION_ATTEMPTS:
                            # Add correction message and retry
                            messages.append(Message(role="assistant", content=response))
                            messages.append(build_correction_message(result.errors))
                            print_warning(f"Regenerating due to validation errors (attempt {attempt + 1})...")
                            continue
                        else:
                            # Max retries reached, use with warning
                            print_warning("Validation issues detected but proceeding:")
                            for error in result.errors:
                                click.echo(f"  - {error}")

                    # Show warnings if any
                    if result.warnings and format == "rich":
                        for warning in result.warnings:
                            print_warning(warning)

                recommendation.validation_status = "valid" if not last_errors else "warning"
                break

            except ValidationError as e:
                last_errors = e.violations
                if attempt < MAX_REGENERATION_ATTEMPTS:
                    messages.append(build_correction_message(e.violations))
                    print_warning(f"Parse error, regenerating (attempt {attempt + 1})...")
                    continue
                else:
                    raise

        if recommendation is None:
            raise ValidationError("Failed to generate valid recommendation after retries")

        # Create bottleneck from recommendation
        bottleneck = Bottleneck(description=recommendation.bottleneck)

        # Update config with new bottleneck
        config_manager.update_bottleneck(bottleneck)
        config.update_last_interaction()
        config_manager.save()

        # Save interaction to memory
        memory_manager.add_interaction(
            question=question,
            bottleneck=bottleneck,
            recommendation=recommendation,
            personas_used=recommendation.personas_used,
        )

        # Display recommendation
        print_recommendation(recommendation, format=format)

    except NotInitializedError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(1)
    except AIClientError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(4)
    except ValidationError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(3)
    except FocusAgentError as e:
        print_error(e.message, suggestion=e.suggestion)
        raise SystemExit(e.exit_code)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        raise SystemExit(1)
