"""Response parsing for Focus Agent.

Extracts the 6 required sections from AI output and converts
to structured Recommendation objects.
"""

import re
from datetime import date, datetime, timedelta
from typing import Optional

from focus_agent.models.recommendation import (
    Recommendation,
    ActionPlan,
    ActionStep,
)
from focus_agent.utils.errors import ValidationError


def parse_recommendation(response_text: str) -> Recommendation:
    """Parse AI response into a Recommendation object.

    Args:
        response_text: Raw AI response text

    Returns:
        Parsed Recommendation object

    Raises:
        ValidationError: If response cannot be parsed
    """
    # Extract each section
    bottleneck = _extract_section(response_text, "Current Bottleneck", "Recommended Focus")
    focus = _extract_section(response_text, "Recommended Focus", "Why This Focus")
    why = _extract_section(response_text, "Why This Focus", "Plan")
    plan_text = _extract_section(response_text, "Plan", "Ignore List")
    ignore_list = _extract_ignore_list(response_text)
    direction = _extract_section(response_text, "Project Direction", None)

    # Validate required sections
    missing = []
    if not bottleneck:
        missing.append("Current Bottleneck")
    if not focus:
        missing.append("Recommended Focus")
    if not why:
        missing.append("Why This Focus")
    if not plan_text:
        missing.append("Plan")
    if not ignore_list:
        missing.append("Ignore List")
    if not direction:
        missing.append("Project Direction")

    if missing:
        raise ValidationError(
            f"Response missing required sections: {', '.join(missing)}",
            violations=[f"Missing section: {s}" for s in missing],
        )

    # Parse the plan
    plan = _parse_plan(plan_text)

    return Recommendation(
        bottleneck=bottleneck,
        focus=focus,
        why=why,
        plan=plan,
        ignore_list=ignore_list,
        direction=direction,
        generated_at=datetime.now(),
        validation_status="parsed",
    )


def _extract_section(
    text: str,
    section_name: str,
    next_section: Optional[str] = None,
) -> str:
    """Extract content between section headers.

    Args:
        text: Full response text
        section_name: Name of section to extract
        next_section: Name of following section (for boundary)

    Returns:
        Extracted section content, or empty string
    """
    # Try various header formats
    patterns = [
        rf"##\s*{section_name}\s*\n(.*?)(?=##|\Z)",
        rf"\*\*{section_name}\*\*\s*\n(.*?)(?=\*\*|\Z)",
        rf"{section_name}:\s*\n(.*?)(?=\n\n|\Z)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            content = match.group(1).strip()

            # If we know the next section, trim at that boundary
            if next_section:
                for sep in [f"## {next_section}", f"**{next_section}**", f"{next_section}:"]:
                    if sep.lower() in content.lower():
                        idx = content.lower().index(sep.lower())
                        content = content[:idx].strip()
                        break

            return content

    return ""


def _extract_ignore_list(text: str) -> list[str]:
    """Extract ignore list items from response.

    Args:
        text: Full response text

    Returns:
        List of ignore list items
    """
    # Find the ignore list section
    section = _extract_section(text, "Ignore List", "Project Direction")
    if not section:
        return []

    # Extract list items (lines starting with -, *, or numbers)
    items = []
    for line in section.split("\n"):
        line = line.strip()
        if line.startswith(("-", "*", "•")):
            item = line.lstrip("-*• ").strip()
            if item:
                items.append(item)
        elif re.match(r"^\d+\.", line):
            item = re.sub(r"^\d+\.\s*", "", line).strip()
            if item:
                items.append(item)

    return items


def _parse_plan(plan_text: str) -> ActionPlan:
    """Parse plan text into ActionPlan object.

    Args:
        plan_text: Plan section text

    Returns:
        ActionPlan object

    Raises:
        ValidationError: If plan cannot be parsed
    """
    # Extract duration
    duration_match = re.search(r"Duration:\s*(\d+)\s*weeks?", plan_text, re.IGNORECASE)
    if duration_match:
        duration_weeks = int(duration_match.group(1))
    else:
        # Try to find standalone number
        weeks_match = re.search(r"(\d+)\s*weeks?", plan_text, re.IGNORECASE)
        duration_weeks = int(weeks_match.group(1)) if weeks_match else 2

    # Clamp to valid range
    duration_weeks = max(2, min(4, duration_weeks))

    # Extract steps
    steps = []
    step_patterns = [
        r"(\d+)\.\s*(.+?)(?=\n\d+\.|\Z)",  # Numbered list
        r"[-*•]\s*(.+?)(?=\n[-*•]|\Z)",  # Bullet list
    ]

    # Try numbered list first
    numbered_matches = re.findall(r"(\d+)\.\s*([^\n]+)", plan_text)
    if numbered_matches:
        for num, content in numbered_matches[:3]:  # Max 3 steps
            step = _parse_step(content, duration_weeks)
            if step:
                steps.append(step)

    # If no numbered steps, try bullets
    if not steps:
        bullet_matches = re.findall(r"[-*•]\s*([^\n]+)", plan_text)
        for content in bullet_matches[:3]:
            step = _parse_step(content, duration_weeks)
            if step:
                steps.append(step)

    # If still no steps, create a default
    if not steps:
        # Extract any action-like sentence
        lines = [l.strip() for l in plan_text.split("\n") if l.strip() and not l.startswith("Duration")]
        for line in lines[:3]:
            if len(line) > 10:
                step = _parse_step(line, duration_weeks)
                if step:
                    steps.append(step)
                    break

    # Ensure at least one step
    if not steps:
        raise ValidationError(
            "Could not parse any action steps from plan",
            violations=["Plan section contains no parseable steps"],
        )

    return ActionPlan(duration_weeks=duration_weeks, steps=steps)


def _parse_step(content: str, plan_duration_weeks: int) -> Optional[ActionStep]:
    """Parse a single step from text.

    Args:
        content: Step text content
        plan_duration_weeks: Plan duration for deadline calculation

    Returns:
        ActionStep object, or None if unparseable
    """
    if not content or len(content) < 5:
        return None

    # Clean content
    content = content.strip()

    # Try to extract metric from content
    metric_match = re.search(
        r"(?:metric|measure|track):\s*([a-zA-Z_]+)",
        content,
        re.IGNORECASE
    )
    if metric_match:
        metric = metric_match.group(1)
    else:
        # Generate metric from description
        metric = _generate_metric_name(content)

    # Try to extract target
    target_match = re.search(
        r"(?:target|goal|→|->):\s*(\d+(?:\.\d+)?)",
        content,
        re.IGNORECASE
    )
    if target_match:
        target = float(target_match.group(1))
    else:
        # Look for any number that could be a target
        number_match = re.search(r"(\d+(?:\.\d+)?)\s*%?", content)
        target = float(number_match.group(1)) if number_match else 100.0

    # Try to extract deadline
    deadline_match = re.search(
        r"(?:deadline|by|due):\s*(\d{4}-\d{2}-\d{2})",
        content,
        re.IGNORECASE
    )
    if deadline_match:
        try:
            deadline = date.fromisoformat(deadline_match.group(1))
        except ValueError:
            deadline = date.today() + timedelta(weeks=plan_duration_weeks // 2)
    else:
        # Default to half the plan duration
        deadline = date.today() + timedelta(weeks=max(1, plan_duration_weeks // 2))

    # Clean description (remove parsed parts)
    description = content
    for pattern in [
        r"\s*(?:metric|measure|track):\s*[a-zA-Z_]+",
        r"\s*(?:target|goal|→|->):\s*\d+(?:\.\d+)?",
        r"\s*(?:deadline|by|due):\s*\d{4}-\d{2}-\d{2}",
    ]:
        description = re.sub(pattern, "", description, flags=re.IGNORECASE)
    description = description.strip()

    if len(description) < 5:
        description = content[:200]  # Use original if cleaned is too short

    return ActionStep(
        description=description[:200],
        metric=metric,
        target=target,
        deadline=deadline,
    )


def _generate_metric_name(description: str) -> str:
    """Generate a metric name from description.

    Args:
        description: Step description

    Returns:
        Snake_case metric name
    """
    # Common action-to-metric mappings
    mappings = {
        "ship": "shipped",
        "launch": "launched",
        "implement": "implemented",
        "create": "created",
        "build": "built",
        "deploy": "deployed",
        "test": "tests_passed",
        "write": "docs_written",
        "fix": "bugs_fixed",
        "reduce": "reduction_percent",
        "increase": "increase_percent",
    }

    description_lower = description.lower()

    for verb, metric in mappings.items():
        if verb in description_lower:
            return metric

    # Default: extract first few words and make snake_case
    words = re.findall(r"[a-zA-Z]+", description)[:3]
    if words:
        return "_".join(w.lower() for w in words)

    return "task_completed"
