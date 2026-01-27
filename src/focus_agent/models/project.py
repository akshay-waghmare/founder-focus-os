"""Project context model for Focus Agent."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ProjectType(str, Enum):
    """Supported project types."""

    SOFTWARE = "software"
    BUSINESS = "business"
    LEARNING = "learning"
    PERSONAL = "personal"


class ProjectContext(BaseModel):
    """Represents the current state of a user's project being advised by the Focus Agent.

    Attributes:
        name: Project name, user-defined during `focus init`
        type: One of software, business, learning, personal
        description: Brief project description (max 500 chars)
        goals: High-level objectives (max 5 items)
        constraints: Resource limits (e.g., budget, timeline, team_size)
        created_at: Initialization timestamp
        last_interaction_at: Most recent `focus ask` timestamp
    """

    name: str = Field(..., min_length=1, max_length=100, description="Project name")
    type: ProjectType = Field(..., description="Project type category")
    description: Optional[str] = Field(
        default=None, max_length=500, description="Brief project description"
    )
    goals: list[str] = Field(
        default_factory=list, max_length=5, description="High-level objectives"
    )
    constraints: dict[str, str | int | float] = Field(
        default_factory=dict, description="Resource limits"
    )
    created_at: datetime = Field(
        default_factory=datetime.now, description="Initialization timestamp"
    )
    last_interaction_at: Optional[datetime] = Field(
        default=None, description="Most recent focus ask timestamp"
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate project name contains only allowed characters."""
        import re

        if not re.match(r"^[a-zA-Z0-9\s\-_]+$", v):
            raise ValueError(
                "Project name must contain only alphanumeric characters, spaces, hyphens, and underscores"
            )
        return v.strip()

    @field_validator("goals")
    @classmethod
    def validate_goals(cls, v: list[str]) -> list[str]:
        """Validate goals list has max 5 items, each max 200 chars."""
        if len(v) > 5:
            raise ValueError("Maximum 5 goals allowed")
        for i, goal in enumerate(v):
            if len(goal) > 200:
                raise ValueError(f"Goal {i + 1} exceeds 200 character limit")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Focus Agent MVP",
                    "type": "software",
                    "description": "Build a CLI tool that helps developers decide what to work on",
                    "goals": [
                        "Launch usable MVP in 4 weeks",
                        "Get 10 users trying the tool",
                    ],
                    "constraints": {"timeline": "4 weeks", "team_size": 1},
                    "created_at": "2026-01-27T09:00:00Z",
                }
            ]
        }
    }
