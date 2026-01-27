"""Conversation memory and interaction models for Focus Agent."""

from datetime import datetime
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from focus_agent.models.bottleneck import Bottleneck
from focus_agent.models.recommendation import Recommendation


class InteractionOutcome(BaseModel):
    """Reported outcome of a recommendation.

    Users report outcomes via `focus report` to inform future recommendations.

    Attributes:
        reported_at: When outcome was reported
        summary: User's description of what happened
        metric_changes: Dict of metric_name -> new_value
        bottleneck_resolved: Whether the bottleneck was addressed
        notes: Additional context or learnings
    """

    reported_at: datetime = Field(
        default_factory=datetime.now, description="When outcome was reported"
    )
    summary: str = Field(
        ..., min_length=5, max_length=500, description="What happened"
    )
    metric_changes: dict[str, float] = Field(
        default_factory=dict, description="Metric name to new value"
    )
    bottleneck_resolved: bool = Field(
        default=False, description="Whether bottleneck was addressed"
    )
    notes: Optional[str] = Field(
        default=None, max_length=1000, description="Additional context"
    )


class Interaction(BaseModel):
    """A single conversation turn between user and Focus Agent.

    Records the user's question, the identified bottleneck, the recommendation
    provided, and any reported outcome.

    Attributes:
        id: Unique interaction identifier
        timestamp: When interaction occurred
        user_question: What the user asked
        bottleneck: The identified constraint at this time
        recommendation: The full recommendation provided
        outcome: Reported result (if any)
        personas_used: Which personas contributed
    """

    id: str = Field(..., description="Unique interaction identifier")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="When interaction occurred"
    )
    user_question: str = Field(
        ..., min_length=1, max_length=1000, description="What the user asked"
    )
    bottleneck: Bottleneck = Field(..., description="Identified constraint")
    recommendation: Recommendation = Field(..., description="Provided recommendation")
    outcome: Optional[InteractionOutcome] = Field(
        default=None, description="Reported result"
    )
    personas_used: list[str] = Field(
        default_factory=list, description="Contributing personas"
    )

    @classmethod
    def generate_id(cls) -> str:
        """Generate a unique interaction ID.

        Returns:
            UUID-based identifier string
        """
        import uuid

        return str(uuid.uuid4())[:8]

    def add_outcome(self, outcome: InteractionOutcome) -> None:
        """Add an outcome to this interaction.

        Args:
            outcome: The outcome to add
        """
        self.outcome = outcome


class ConversationMemory(BaseModel):
    """Persistent conversation history for a project.

    Manages the collection of interactions, handles auto-archiving when
    the count exceeds thresholds, and provides access to recent context.

    Attributes:
        interactions: List of all interactions in chronological order
        total_count: Total number of interactions (including archived)
        archived_files: Paths to archived memory files
        active_window_size: Number of recent interactions to keep active
        archive_threshold: Number of interactions before triggering archive
    """

    interactions: list[Interaction] = Field(
        default_factory=list, description="All interactions chronologically"
    )
    total_count: int = Field(
        default=0, description="Total including archived"
    )
    archived_files: list[Path] = Field(
        default_factory=list, description="Archived memory file paths"
    )
    active_window_size: int = Field(
        default=50, ge=10, le=100, description="Recent interactions to keep"
    )
    archive_threshold: int = Field(
        default=100, ge=50, le=200, description="Trigger archive at this count"
    )

    @field_validator("archived_files", mode="before")
    @classmethod
    def convert_paths(cls, v: list) -> list[Path]:
        """Convert string paths to Path objects."""
        return [Path(p) if isinstance(p, str) else p for p in v]

    def add_interaction(self, interaction: Interaction) -> None:
        """Add a new interaction to memory.

        Args:
            interaction: The interaction to add
        """
        self.interactions.append(interaction)
        self.total_count += 1

    def get_recent(self, count: Optional[int] = None) -> list[Interaction]:
        """Get the most recent interactions.

        Args:
            count: Number of interactions to return (defaults to active_window_size)

        Returns:
            List of recent interactions (newest last)
        """
        limit = count or self.active_window_size
        return self.interactions[-limit:]

    def get_recent_bottlenecks(self, count: int = 5) -> list[Bottleneck]:
        """Get bottlenecks from recent interactions.

        Args:
            count: Number of recent interactions to check

        Returns:
            List of bottlenecks from recent interactions
        """
        recent = self.get_recent(count)
        return [i.bottleneck for i in recent]

    def needs_archiving(self) -> bool:
        """Check if memory needs archiving.

        Returns:
            True if interaction count exceeds archive threshold
        """
        return len(self.interactions) >= self.archive_threshold

    def archive_old_interactions(self, archive_dir: Path) -> Optional[Path]:
        """Archive old interactions to a file.

        Keeps the most recent active_window_size interactions and archives the rest.

        Args:
            archive_dir: Directory to store archive files

        Returns:
            Path to the archive file, or None if no archiving needed
        """
        if not self.needs_archiving():
            return None

        # Determine interactions to archive
        archive_count = len(self.interactions) - self.active_window_size
        if archive_count <= 0:
            return None

        to_archive = self.interactions[:archive_count]
        self.interactions = self.interactions[archive_count:]

        # Create archive file
        archive_dir.mkdir(parents=True, exist_ok=True)
        archive_name = f"memory_archive_{datetime.now().strftime('%Y-%m')}.json"
        archive_path = archive_dir / archive_name

        # Write compressed archive (just bottlenecks and outcomes, not full recommendations)
        import json

        archived_data = []
        for interaction in to_archive:
            archived_data.append({
                "id": interaction.id,
                "timestamp": interaction.timestamp.isoformat(),
                "question": interaction.user_question[:200],  # Truncate
                "bottleneck": interaction.bottleneck.description,
                "outcome_summary": interaction.outcome.summary if interaction.outcome else None,
                "bottleneck_resolved": interaction.outcome.bottleneck_resolved if interaction.outcome else False,
            })

        # Append to existing archive or create new
        existing_data = []
        if archive_path.exists():
            with open(archive_path, "r", encoding="utf-8") as f:
                existing_data = json.load(f)

        existing_data.extend(archived_data)

        with open(archive_path, "w", encoding="utf-8") as f:
            json.dump(existing_data, f, indent=2)

        if archive_path not in self.archived_files:
            self.archived_files.append(archive_path)

        return archive_path

    def find_interaction_by_id(self, interaction_id: str) -> Optional[Interaction]:
        """Find an interaction by its ID.

        Args:
            interaction_id: The ID to search for

        Returns:
            The interaction if found, None otherwise
        """
        for interaction in self.interactions:
            if interaction.id == interaction_id:
                return interaction
        return None

    def get_last_interaction(self) -> Optional[Interaction]:
        """Get the most recent interaction.

        Returns:
            The last interaction, or None if no interactions
        """
        return self.interactions[-1] if self.interactions else None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "interactions": [],
                    "total_count": 0,
                    "archived_files": [],
                    "active_window_size": 50,
                    "archive_threshold": 100,
                }
            ]
        }
    }
