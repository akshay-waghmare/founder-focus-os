"""Recommendation and action plan models for Focus Agent."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class ActionStep(BaseModel):
    """A single concrete action within an ActionPlan.

    Attributes:
        description: What to do (max 200 chars, should start with action verb)
        metric: Metric name to track (must match existing MetricTracker or be creatable)
        target: Success threshold value
        deadline: When this step should complete (within plan horizon)
    """

    description: str = Field(
        ..., min_length=5, max_length=200, description="What to do"
    )
    metric: str = Field(..., min_length=1, max_length=100, description="Metric to track")
    target: float = Field(..., description="Success threshold")
    deadline: date = Field(..., description="Step completion deadline")

    @field_validator("description")
    @classmethod
    def validate_starts_with_verb(cls, v: str) -> str:
        """Warn if description doesn't start with an action verb (soft validation)."""
        # Common action verbs for recommendations
        action_verbs = {
            "ship", "launch", "implement", "create", "build", "add", "remove",
            "update", "fix", "test", "validate", "measure", "track", "deploy",
            "write", "design", "refactor", "optimize", "reduce", "increase",
            "complete", "finish", "deliver", "send", "schedule", "setup",
            "configure", "integrate", "connect", "analyze", "review", "document"
        }
        first_word = v.split()[0].lower() if v.split() else ""
        # This is a soft check - we don't raise, just return as-is
        # The validator in validator.py can enforce stricter rules
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "description": "Ship email-only signup with magic link",
                    "metric": "signup_completion_rate",
                    "target": 60.0,
                    "deadline": "2026-02-03",
                }
            ]
        }
    }


class ActionPlan(BaseModel):
    """A time-bounded experiment with specific steps and metrics.

    Constitutional Constraint: Maximum 3 steps, 2-4 week duration.

    Attributes:
        duration_weeks: Plan horizon in weeks (must be 2-4)
        steps: 1-3 concrete actions (ordered by sequence)
        dependencies: Explicit prerequisite conditions
    """

    duration_weeks: int = Field(
        ..., ge=2, le=4, description="Plan horizon in weeks (2-4)"
    )
    steps: list[ActionStep] = Field(
        ..., min_length=1, max_length=3, description="1-3 concrete actions"
    )
    dependencies: list[str] = Field(
        default_factory=list, description="Prerequisite conditions"
    )

    @field_validator("steps")
    @classmethod
    def validate_step_count(cls, v: list[ActionStep]) -> list[ActionStep]:
        """Enforce constitutional constraint: maximum 3 steps."""
        if len(v) > 3:
            raise ValueError(
                "Constitutional violation: Plan cannot have more than 3 steps. "
                "Focus on the essential minimum."
            )
        if len(v) < 1:
            raise ValueError("Plan must have at least 1 step.")
        return v

    @model_validator(mode="after")
    def validate_deadlines_within_horizon(self) -> "ActionPlan":
        """Ensure all step deadlines are within the plan duration."""
        if not self.steps:
            return self

        today = date.today()
        max_deadline = date.fromordinal(today.toordinal() + (self.duration_weeks * 7))

        for i, step in enumerate(self.steps):
            if step.deadline > max_deadline:
                raise ValueError(
                    f"Step {i + 1} deadline ({step.deadline}) exceeds plan horizon of {self.duration_weeks} weeks"
                )

        return self

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "duration_weeks": 2,
                    "steps": [
                        {
                            "description": "Ship email-only signup",
                            "metric": "signup_completion_rate",
                            "target": 60.0,
                            "deadline": "2026-02-03",
                        }
                    ],
                    "dependencies": [],
                }
            ]
        }
    }


class Recommendation(BaseModel):
    """A complete Focus Agent recommendation following the 6-section format.

    Constitutional Format Requirements:
    1. Bottleneck - One sentence identifying the constraint
    2. Focus - One clear action to take
    3. Why - 2-3 sentences explaining the reasoning
    4. Plan - 1-3 steps with metrics (2-4 week horizon)
    5. Ignore List - 3-10 things to explicitly NOT do
    6. Direction - One-sentence strategic compass

    Attributes:
        bottleneck: One sentence identifying the constraint
        focus: One clear action to take
        why: 2-3 sentences explaining the reasoning
        plan: Action plan with steps and metrics
        ignore_list: Things to explicitly NOT do (3-10 items)
        direction: One-sentence strategic compass
        generated_at: When recommendation was created
        personas_used: Which personas contributed to this recommendation
        validation_status: Whether recommendation passed constitutional validation
    """

    bottleneck: str = Field(
        ..., min_length=10, max_length=300, description="One sentence identifying the constraint"
    )
    focus: str = Field(
        ..., min_length=5, max_length=300, description="One clear action to take"
    )
    why: str = Field(
        ..., min_length=20, max_length=500, description="2-3 sentences explaining reasoning"
    )
    plan: ActionPlan = Field(..., description="Action plan with steps and metrics")
    ignore_list: list[str] = Field(
        ..., min_length=3, max_length=10, description="Things to explicitly NOT do"
    )
    direction: str = Field(
        ..., min_length=10, max_length=200, description="One-sentence strategic compass"
    )
    generated_at: datetime = Field(
        default_factory=datetime.now, description="When recommendation was created"
    )
    personas_used: list[str] = Field(
        default_factory=list, description="Personas that contributed"
    )
    validation_status: str = Field(
        default="pending", description="Constitutional validation status"
    )

    @field_validator("ignore_list")
    @classmethod
    def validate_ignore_list_count(cls, v: list[str]) -> list[str]:
        """Enforce constitutional constraint: 3-10 ignore list items."""
        if len(v) < 3:
            raise ValueError(
                "Constitutional violation: Ignore list must have at least 3 items. "
                "Explicitly state what NOT to focus on."
            )
        if len(v) > 10:
            raise ValueError(
                "Ignore list should have at most 10 items. Be more selective."
            )
        return v

    def to_display_text(self) -> str:
        """Format recommendation for terminal display.

        Returns:
            Formatted string with all 6 sections
        """
        lines = [
            "## Current Bottleneck",
            self.bottleneck,
            "",
            "## Recommended Focus",
            self.focus,
            "",
            "## Why This Focus",
            self.why,
            "",
            "## Plan",
            f"Duration: {self.plan.duration_weeks} weeks",
        ]

        for i, step in enumerate(self.plan.steps, 1):
            lines.append(f"{i}. {step.description}")
            lines.append(f"   Metric: {step.metric} → {step.target}")
            lines.append(f"   Deadline: {step.deadline}")

        lines.extend(["", "## Ignore List"])
        for item in self.ignore_list:
            lines.append(f"- {item}")

        lines.extend(["", "## Project Direction", self.direction])

        if self.personas_used:
            lines.extend(["", f"*Advisors: {', '.join(self.personas_used)}*"])

        return "\n".join(lines)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "bottleneck": "User onboarding conversion drops 70% at signup form",
                    "focus": "Implement progressive signup (email-only first, details later)",
                    "why": "Friction analysis shows users abandon when faced with 8 required fields.",
                    "plan": {
                        "duration_weeks": 2,
                        "steps": [
                            {
                                "description": "Ship email-only signup",
                                "metric": "signup_completion_rate",
                                "target": 60.0,
                                "deadline": "2026-02-03",
                            }
                        ],
                    },
                    "ignore_list": [
                        "OAuth integration",
                        "Email verification before first login",
                        "Password strength requirements",
                    ],
                    "direction": "Minimize signup friction to unlock activation bottleneck",
                }
            ]
        }
    }
