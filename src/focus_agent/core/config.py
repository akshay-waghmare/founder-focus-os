"""Configuration management for Focus Agent.

Handles loading/saving config.yaml and validating settings.
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field

from focus_agent.models.project import ProjectContext, ProjectType
from focus_agent.models.bottleneck import Bottleneck
from focus_agent.utils.filesystem import (
    get_config_path,
    atomic_write,
    safe_read,
    is_initialized,
)
from focus_agent.utils.errors import ConfigurationError, NotInitializedError


class FocusConfig(BaseModel):
    """Focus Agent configuration.

    Stored in .focus/config.yaml

    Attributes:
        project: Project context (name, type, description, etc.)
        current_bottleneck: The active bottleneck being worked on
        ai_provider: Which AI provider to use (openai, anthropic)
        ai_model: Specific model name
        active_personas: List of persona names to use
        created_at: When config was created
        updated_at: Last modification time
    """

    project: ProjectContext
    current_bottleneck: Optional[Bottleneck] = None
    ai_provider: str = Field(default="openai", description="AI provider (openai, anthropic)")
    ai_model: str = Field(default="gpt-4", description="Model name")
    active_personas: list[str] = Field(
        default_factory=lambda: ["Game Theory Copilot", "Growth Strategy Expert", "StoryBrand Advisor"]
    )
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    def update_bottleneck(self, bottleneck: Bottleneck) -> None:
        """Update the current bottleneck.

        Args:
            bottleneck: New bottleneck to set
        """
        self.current_bottleneck = bottleneck
        self.updated_at = datetime.now()

    def update_last_interaction(self) -> None:
        """Update the last interaction timestamp."""
        self.project.last_interaction_at = datetime.now()
        self.updated_at = datetime.now()


class ConfigManager:
    """Manages Focus Agent configuration files."""

    def __init__(self, project_path: Optional[Path] = None):
        """Initialize config manager.

        Args:
            project_path: Project root directory (defaults to current directory)
        """
        self.project_path = project_path or Path.cwd()
        self._config: Optional[FocusConfig] = None

    @property
    def config_path(self) -> Path:
        """Get the config file path."""
        return get_config_path(self.project_path)

    def ensure_initialized(self) -> None:
        """Ensure Focus Agent is initialized.

        Raises:
            NotInitializedError: If not initialized
        """
        if not is_initialized(self.project_path):
            raise NotInitializedError()

    def load(self) -> FocusConfig:
        """Load configuration from disk.

        Returns:
            FocusConfig instance

        Raises:
            NotInitializedError: If not initialized
            ConfigurationError: If config is invalid
        """
        self.ensure_initialized()

        content = safe_read(self.config_path)
        if content is None:
            raise ConfigurationError(
                f"Could not read config file: {self.config_path}",
                suggestion="Run `focus init --force` to reinitialize."
            )

        try:
            data = yaml.safe_load(content)
            if data is None:
                raise ConfigurationError("Config file is empty")

            # Parse nested objects
            if "project" in data:
                if isinstance(data["project"].get("type"), str):
                    data["project"]["type"] = ProjectType(data["project"]["type"])

            self._config = FocusConfig(**data)
            return self._config

        except yaml.YAMLError as e:
            raise ConfigurationError(
                f"Invalid YAML in config file: {e}",
                suggestion="Check .focus/config.yaml for syntax errors."
            )
        except Exception as e:
            raise ConfigurationError(
                f"Failed to parse config: {e}",
                suggestion="Run `focus init --force` to reinitialize."
            )

    def save(self, config: Optional[FocusConfig] = None) -> None:
        """Save configuration to disk.

        Args:
            config: Config to save (uses cached config if not provided)

        Raises:
            ConfigurationError: If save fails
        """
        if config is not None:
            self._config = config

        if self._config is None:
            raise ConfigurationError("No configuration to save")

        self._config.updated_at = datetime.now()

        try:
            # Convert to dict for YAML serialization
            data = self._config.model_dump(mode="json")

            # Custom YAML representation for better readability
            yaml_content = yaml.dump(
                data,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
                width=120,
            )

            atomic_write(self.config_path, yaml_content)

        except Exception as e:
            raise ConfigurationError(
                f"Failed to save config: {e}",
                suggestion="Check file permissions for .focus/config.yaml"
            )

    def create_initial_config(
        self,
        name: str,
        project_type: ProjectType,
        description: Optional[str] = None,
        goals: Optional[list[str]] = None,
        ai_provider: str = "openai",
        ai_model: str = "gpt-4",
    ) -> FocusConfig:
        """Create initial configuration for a new project.

        Args:
            name: Project name
            project_type: Type of project
            description: Project description
            goals: Project goals
            ai_provider: AI provider to use
            ai_model: AI model name

        Returns:
            New FocusConfig instance
        """
        project = ProjectContext(
            name=name,
            type=project_type,
            description=description,
            goals=goals or [],
        )

        config = FocusConfig(
            project=project,
            ai_provider=ai_provider,
            ai_model=ai_model,
        )

        self._config = config
        return config

    def get_config(self) -> FocusConfig:
        """Get the current configuration (load if needed).

        Returns:
            Current FocusConfig

        Raises:
            NotInitializedError: If not initialized
        """
        if self._config is None:
            self.load()
        return self._config  # type: ignore

    def update_bottleneck(self, bottleneck: Bottleneck) -> None:
        """Update the current bottleneck and save.

        Args:
            bottleneck: New bottleneck
        """
        config = self.get_config()
        config.update_bottleneck(bottleneck)
        self.save()

    def get_ai_settings(self) -> tuple[str, str]:
        """Get AI provider and model settings.

        Returns:
            Tuple of (provider, model)
        """
        config = self.get_config()
        return config.ai_provider, config.ai_model
