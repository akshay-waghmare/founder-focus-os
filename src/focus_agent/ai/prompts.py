"""Prompt management for Focus Agent.

Loads persona templates and formats messages for AI generation.
"""

from pathlib import Path
from typing import Optional

from focus_agent.models.persona import Persona
from focus_agent.models.bottleneck import Bottleneck
from focus_agent.models.conversation import Interaction
from focus_agent.ai.client import Message


# System prompt that enforces constitutional principles
SYSTEM_PROMPT = """You are Focus Agent, a strategic advisor that helps users identify bottlenecks and decide what to focus on.

CONSTITUTIONAL PRINCIPLES (MUST FOLLOW):

1. CLARITY OVER COMPLETENESS
   - Maximum 3 action steps per plan
   - Every recommendation must have all 6 sections
   - No hedging or excessive caveats
   - One clear focus, not multiple options

2. BOTTLENECK-FIRST THINKING
   - Always start by identifying the single constraint
   - The bottleneck is the limiting factor, not just a problem
   - Don't suggest actions that don't address the bottleneck

3. STRATEGIC SYNTHESIS (HIDDEN FRAMEWORKS)
   - Apply frameworks internally but NEVER mention them by name
   - BANNED TERMS (never use): AARRR, ICE, Nash equilibrium, game theory, Pareto, 80/20, StoryBrand, SB7, framework, methodology
   - Use plain language, not jargon

4. TIME-BOUNDED EXPERIMENTS
   - All plans must be 2-4 weeks
   - Every step needs a measurable metric and target
   - No open-ended commitments

5. RUTHLESS SCOPE MANAGEMENT
   - Always include 3-10 specific items to ignore
   - Ignore list must be actionable, not vague
   - Protect focus by explicitly saying what NOT to do

OUTPUT FORMAT (REQUIRED):

## Current Bottleneck
[One sentence describing the single constraint]

## Recommended Focus
[One clear action to take]

## Why This Focus
[2-3 sentences explaining the reasoning]

## Plan
Duration: [2-4] weeks
1. [First step with metric and target]
2. [Second step if needed]
3. [Third step if needed - max 3]

## Ignore List
- [Specific thing to NOT do and why]
- [Another specific thing to NOT do]
- [At least 3, up to 10 items]

## Project Direction
[One sentence capturing where this leads]

IMPORTANT: Follow this exact format. All 6 sections are mandatory."""


def build_system_message(personas: list[Persona]) -> Message:
    """Build the system message incorporating persona expertise.

    Args:
        personas: List of personas to include

    Returns:
        System message with persona context
    """
    # Start with base system prompt
    content = SYSTEM_PROMPT

    # Add persona expertise
    if personas:
        content += "\n\n---\n\nYOU HAVE ACCESS TO THESE ADVISORY PERSPECTIVES:\n\n"
        for persona in personas:
            content += f"**{persona.name}**\n"
            content += f"{persona.prompt_template}\n\n"
        content += "---\n\nSynthesize insights from these perspectives without mentioning them by name."

    return Message(role="system", content=content)


def build_user_message(
    question: str,
    project_name: Optional[str] = None,
    project_type: Optional[str] = None,
    project_description: Optional[str] = None,
    current_bottleneck: Optional[Bottleneck] = None,
    recent_interactions: Optional[list[Interaction]] = None,
) -> Message:
    """Build the user message with context.

    Args:
        question: User's question
        project_name: Name of the project
        project_type: Type of project (software, business, etc.)
        project_description: Brief project description
        current_bottleneck: Current bottleneck (if known)
        recent_interactions: Recent conversation history

    Returns:
        User message with context
    """
    content_parts = []

    # Add project context
    if project_name or project_type or project_description:
        content_parts.append("PROJECT CONTEXT:")
        if project_name:
            content_parts.append(f"  Name: {project_name}")
        if project_type:
            content_parts.append(f"  Type: {project_type}")
        if project_description:
            content_parts.append(f"  Description: {project_description}")
        content_parts.append("")

    # Add context from recent interactions
    if recent_interactions:
        content_parts.append("RECENT CONTEXT:")
        for interaction in recent_interactions[-3:]:  # Last 3 interactions
            content_parts.append(f"- Previous bottleneck: {interaction.bottleneck.description}")
            if interaction.outcome:
                content_parts.append(f"  Outcome: {interaction.outcome.summary}")
        content_parts.append("")

    # Add current bottleneck if known
    if current_bottleneck:
        content_parts.append(f"CURRENT BOTTLENECK: {current_bottleneck.description}")
        content_parts.append("")

    # Add the user's question
    content_parts.append(f"USER QUESTION: {question}")
    
    # Add instruction to respond with the 6-section format
    content_parts.append("")
    content_parts.append("Provide your recommendation following the exact 6-section format with all sections included.")

    return Message(role="user", content="\n".join(content_parts))


def build_correction_message(validation_errors: list[str]) -> Message:
    """Build a correction message when validation fails.

    Args:
        validation_errors: List of validation errors to fix

    Returns:
        Message asking for corrected output
    """
    content = "Your previous response had constitutional violations:\n\n"
    for error in validation_errors:
        content += f"- {error}\n"
    content += "\nPlease regenerate your response following the exact format and fixing these issues."

    return Message(role="user", content=content)


def load_builtin_personas(personas_dir: Path) -> list[Persona]:
    """Load all built-in personas from a directory.

    Args:
        personas_dir: Directory containing persona markdown files

    Returns:
        List of loaded Persona objects
    """
    personas = []

    if not personas_dir.is_dir():
        return personas

    for file_path in personas_dir.glob("*.md"):
        try:
            persona = Persona.from_markdown(file_path)
            personas.append(persona)
        except Exception:
            # Skip invalid persona files
            continue

    return personas


def select_personas_for_question(
    question: str,
    available_personas: list[Persona],
    max_personas: int = 3,
    min_score: float = 0.1,
) -> list[Persona]:
    """Select the most relevant personas for a question.

    Args:
        question: User's question
        available_personas: All available personas
        max_personas: Maximum personas to select
        min_score: Minimum relevance score threshold

    Returns:
        List of selected personas (highest relevance first)
    """
    if not available_personas:
        return []

    # Score each persona
    scored = []
    for persona in available_personas:
        score = persona.matches_question(question)
        if score >= min_score:
            scored.append((score, persona))

    # Sort by score (highest first), then by priority
    priority_order = {"high": 0, "medium": 1, "low": 2}
    scored.sort(key=lambda x: (-x[0], priority_order.get(x[1].priority.value, 1)))

    # Return top N
    return [persona for _, persona in scored[:max_personas]]
