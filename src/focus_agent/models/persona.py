"""Persona model for Focus Agent."""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class PersonaType(str, Enum):
    """Type of persona - built-in or custom."""

    BUILTIN = "builtin"
    CUSTOM = "custom"


class PersonaPriority(str, Enum):
    """Priority level for persona selection tie-breaking."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Persona(BaseModel):
    """A strategic advisor with domain-specific expertise.

    Personas are loaded from markdown files with YAML frontmatter.
    Built-in personas include Game Theory Copilot, Growth Strategy Expert,
    and StoryBrand Advisor.

    Attributes:
        name: Display name (e.g., "Game Theory Copilot")
        type: Whether builtin or custom
        expertise: Domain keywords for activation scoring
        activation_keywords: Trigger words in user questions
        priority: Tie-breaker when multiple personas match
        prompt_template: Full persona prompt (loaded from markdown)
        file_path: Location of source markdown file
        loaded_at: When persona was loaded/validated
        description: Brief description of persona's role
    """

    name: str = Field(
        ..., min_length=1, max_length=100, description="Display name"
    )
    type: PersonaType = Field(..., description="Built-in or custom")
    expertise: list[str] = Field(
        ..., min_length=1, max_length=10, description="Domain keywords"
    )
    activation_keywords: list[str] = Field(
        ..., min_length=1, max_length=20, description="Trigger words in questions"
    )
    priority: PersonaPriority = Field(
        default=PersonaPriority.MEDIUM, description="Selection priority"
    )
    prompt_template: str = Field(
        ..., min_length=50, description="Full persona prompt"
    )
    file_path: Optional[Path] = Field(
        default=None, description="Source markdown file location"
    )
    loaded_at: datetime = Field(
        default_factory=datetime.now, description="When loaded/validated"
    )
    description: str = Field(
        default="", max_length=300, description="Brief role description"
    )

    @field_validator("name")
    @classmethod
    def validate_unique_name_format(cls, v: str) -> str:
        """Ensure name is properly formatted."""
        return v.strip()

    @field_validator("expertise")
    @classmethod
    def validate_expertise_keywords(cls, v: list[str]) -> list[str]:
        """Ensure expertise keywords are lowercase and trimmed."""
        return [kw.lower().strip() for kw in v]

    @field_validator("activation_keywords")
    @classmethod
    def validate_activation_keywords(cls, v: list[str]) -> list[str]:
        """Ensure activation keywords are lowercase and trimmed."""
        return [kw.lower().strip() for kw in v]

    def matches_question(self, question: str) -> float:
        """Calculate relevance score for a user question.

        Uses keyword matching against expertise and activation_keywords.
        Higher scores indicate more relevant personas.

        Args:
            question: The user's question text

        Returns:
            Relevance score between 0.0 and 1.0
        """
        question_lower = question.lower()
        question_words = set(question_lower.split())

        # Check activation keywords (higher weight)
        activation_matches = sum(
            1 for kw in self.activation_keywords if kw in question_lower
        )

        # Check expertise keywords
        expertise_matches = sum(
            1 for kw in self.expertise if kw in question_words or kw in question_lower
        )

        # Calculate weighted score
        max_activation = len(self.activation_keywords) or 1
        max_expertise = len(self.expertise) or 1

        activation_score = activation_matches / max_activation * 0.6
        expertise_score = expertise_matches / max_expertise * 0.4

        return min(1.0, activation_score + expertise_score)

    @classmethod
    def from_markdown(cls, file_path: Path) -> "Persona":
        """Load a persona from a markdown file with YAML frontmatter.

        Expected format:
        ```
        ---
        name: Game Theory Copilot
        type: builtin
        expertise: [strategy, competition, incentives]
        activation_keywords: [competitor, market, pricing, negotiate]
        priority: high
        description: Strategic advisor for competitive dynamics
        ---

        # Prompt content here...
        ```

        Args:
            file_path: Path to the markdown file

        Returns:
            Persona instance

        Raises:
            ValueError: If file format is invalid
        """
        import yaml

        content = file_path.read_text(encoding="utf-8")

        # Parse YAML frontmatter
        if not content.startswith("---"):
            raise ValueError(f"Persona file {file_path} must start with YAML frontmatter (---)")

        parts = content.split("---", 2)
        if len(parts) < 3:
            raise ValueError(f"Invalid frontmatter format in {file_path}")

        frontmatter = yaml.safe_load(parts[1])
        prompt_template = parts[2].strip()

        if not frontmatter:
            raise ValueError(f"Empty frontmatter in {file_path}")

        return cls(
            name=frontmatter.get("name", file_path.stem),
            type=PersonaType(frontmatter.get("type", "custom")),
            expertise=frontmatter.get("expertise", []),
            activation_keywords=frontmatter.get("activation_keywords", []),
            priority=PersonaPriority(frontmatter.get("priority", "medium")),
            prompt_template=prompt_template,
            file_path=file_path,
            description=frontmatter.get("description", ""),
        )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Game Theory Copilot",
                    "type": "builtin",
                    "expertise": ["strategy", "competition", "incentives", "game theory"],
                    "activation_keywords": ["competitor", "market", "pricing", "negotiate"],
                    "priority": "high",
                    "description": "Strategic advisor for competitive dynamics",
                    "prompt_template": "You are a strategic advisor...",
                }
            ]
        }
    }
