"""Memory management for Focus Agent.

Handles loading/saving memory.json, appending interactions, and archiving.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from focus_agent.models.conversation import (
    ConversationMemory,
    Interaction,
    InteractionOutcome,
)
from focus_agent.models.bottleneck import Bottleneck
from focus_agent.models.recommendation import Recommendation
from focus_agent.utils.filesystem import (
    get_memory_path,
    get_checkpoints_dir,
    atomic_write,
    safe_read,
    is_initialized,
)
from focus_agent.utils.errors import MemoryError, NotInitializedError


class MemoryManager:
    """Manages conversation memory and history."""

    def __init__(self, project_path: Optional[Path] = None):
        """Initialize memory manager.

        Args:
            project_path: Project root directory (defaults to current directory)
        """
        self.project_path = project_path or Path.cwd()
        self._memory: Optional[ConversationMemory] = None
        self._checkpoint_counter: int = 0

    @property
    def memory_path(self) -> Path:
        """Get the memory file path."""
        return get_memory_path(self.project_path)

    @property
    def checkpoints_dir(self) -> Path:
        """Get the checkpoints directory path."""
        return get_checkpoints_dir(self.project_path)

    def ensure_initialized(self) -> None:
        """Ensure Focus Agent is initialized.

        Raises:
            NotInitializedError: If not initialized
        """
        if not is_initialized(self.project_path):
            raise NotInitializedError()

    def load(self) -> ConversationMemory:
        """Load memory from disk.

        Returns:
            ConversationMemory instance

        Raises:
            NotInitializedError: If not initialized
            MemoryError: If memory is invalid
        """
        self.ensure_initialized()

        content = safe_read(self.memory_path)
        if content is None:
            # Create empty memory if file doesn't exist
            self._memory = ConversationMemory()
            return self._memory

        try:
            data = json.loads(content)
            self._memory = ConversationMemory(**data)
            return self._memory

        except json.JSONDecodeError as e:
            raise MemoryError(
                f"Invalid JSON in memory file: {e}",
                suggestion="Memory file may be corrupted. Run `focus init --force` to reset."
            )
        except Exception as e:
            raise MemoryError(
                f"Failed to parse memory: {e}",
                suggestion="Run `focus init --force` to reinitialize."
            )

    def save(self, memory: Optional[ConversationMemory] = None) -> None:
        """Save memory to disk.

        Args:
            memory: Memory to save (uses cached memory if not provided)

        Raises:
            MemoryError: If save fails
        """
        if memory is not None:
            self._memory = memory

        if self._memory is None:
            raise MemoryError("No memory to save")

        try:
            data = self._memory.model_dump(mode="json")
            json_content = json.dumps(data, indent=2, default=str)
            atomic_write(self.memory_path, json_content)

        except Exception as e:
            raise MemoryError(
                f"Failed to save memory: {e}",
                suggestion="Check file permissions for .focus/memory.json"
            )

    def create_empty_memory(self) -> ConversationMemory:
        """Create empty memory for a new project.

        Returns:
            New empty ConversationMemory instance
        """
        self._memory = ConversationMemory()
        return self._memory

    def get_memory(self) -> ConversationMemory:
        """Get the current memory (load if needed).

        Returns:
            Current ConversationMemory

        Raises:
            NotInitializedError: If not initialized
        """
        if self._memory is None:
            self.load()
        return self._memory  # type: ignore

    def add_interaction(
        self,
        question: str,
        bottleneck: Bottleneck,
        recommendation: Recommendation,
        personas_used: Optional[list[str]] = None,
    ) -> Interaction:
        """Add a new interaction to memory.

        Args:
            question: User's question
            bottleneck: Identified bottleneck
            recommendation: Generated recommendation
            personas_used: List of persona names that contributed

        Returns:
            The created Interaction
        """
        memory = self.get_memory()

        interaction = Interaction(
            id=Interaction.generate_id(),
            user_question=question,
            bottleneck=bottleneck,
            recommendation=recommendation,
            personas_used=personas_used or [],
        )

        memory.add_interaction(interaction)
        self._checkpoint_counter += 1

        # Auto-checkpoint every 10 interactions
        if self._checkpoint_counter >= 10:
            self._create_checkpoint()
            self._checkpoint_counter = 0

        # Auto-archive if needed
        if memory.needs_archiving():
            archive_dir = self.checkpoints_dir.parent / "archives"
            memory.archive_old_interactions(archive_dir)

        self.save()
        return interaction

    def add_outcome(
        self,
        summary: str,
        metric_changes: Optional[dict[str, float]] = None,
        bottleneck_resolved: bool = False,
        notes: Optional[str] = None,
        interaction_id: Optional[str] = None,
    ) -> InteractionOutcome:
        """Add an outcome to the most recent (or specified) interaction.

        Args:
            summary: What happened
            metric_changes: Dict of metric name to new value
            bottleneck_resolved: Whether bottleneck was addressed
            notes: Additional context
            interaction_id: Specific interaction ID (defaults to most recent)

        Returns:
            The created InteractionOutcome

        Raises:
            MemoryError: If no interactions exist
        """
        memory = self.get_memory()

        if interaction_id:
            interaction = memory.find_interaction_by_id(interaction_id)
            if interaction is None:
                raise MemoryError(f"Interaction not found: {interaction_id}")
        else:
            interaction = memory.get_last_interaction()
            if interaction is None:
                raise MemoryError(
                    "No interactions to report on",
                    suggestion="Run `focus ask` first to get a recommendation."
                )

        outcome = InteractionOutcome(
            summary=summary,
            metric_changes=metric_changes or {},
            bottleneck_resolved=bottleneck_resolved,
            notes=notes,
        )

        interaction.add_outcome(outcome)
        self.save()

        return outcome

    def get_recent_interactions(self, count: Optional[int] = None) -> list[Interaction]:
        """Get recent interactions.

        Args:
            count: Number of interactions to return

        Returns:
            List of recent interactions (newest last)
        """
        memory = self.get_memory()
        return memory.get_recent(count)

    def get_recent_bottlenecks(self, count: int = 5) -> list[Bottleneck]:
        """Get bottlenecks from recent interactions.

        Args:
            count: Number of recent interactions to check

        Returns:
            List of bottlenecks
        """
        memory = self.get_memory()
        return memory.get_recent_bottlenecks(count)

    def get_interaction_count(self) -> int:
        """Get total number of interactions.

        Returns:
            Total interaction count
        """
        memory = self.get_memory()
        return memory.total_count

    def _create_checkpoint(self) -> Optional[Path]:
        """Create a checkpoint snapshot.

        Returns:
            Path to checkpoint file, or None if failed
        """
        try:
            self.checkpoints_dir.mkdir(parents=True, exist_ok=True)

            checkpoint_name = f"{datetime.now().strftime('%Y-%m-%d')}.json"
            checkpoint_path = self.checkpoints_dir / checkpoint_name

            # Create checkpoint data
            memory = self.get_memory()
            checkpoint_data = {
                "timestamp": datetime.now().isoformat(),
                "total_interactions": memory.total_count,
                "recent_interactions": [
                    {
                        "id": i.id,
                        "timestamp": i.timestamp.isoformat(),
                        "question": i.user_question[:200],
                        "bottleneck": i.bottleneck.description,
                    }
                    for i in memory.get_recent(10)
                ],
            }

            content = json.dumps(checkpoint_data, indent=2)
            atomic_write(checkpoint_path, content)

            return checkpoint_path

        except Exception:
            # Silently fail checkpoint creation
            return None

    def get_checkpoints(self) -> list[Path]:
        """Get list of available checkpoint files.

        Returns:
            List of checkpoint file paths, sorted by date
        """
        if not self.checkpoints_dir.is_dir():
            return []
        return sorted(self.checkpoints_dir.glob("*.json"), reverse=True)

    def load_checkpoint(self, checkpoint_path: Path) -> dict:
        """Load a checkpoint file.

        Args:
            checkpoint_path: Path to checkpoint file

        Returns:
            Checkpoint data dict

        Raises:
            MemoryError: If checkpoint is invalid
        """
        try:
            content = checkpoint_path.read_text(encoding="utf-8")
            return json.loads(content)
        except Exception as e:
            raise MemoryError(f"Failed to load checkpoint: {e}")
