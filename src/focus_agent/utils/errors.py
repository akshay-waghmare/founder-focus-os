"""Custom exceptions for Focus Agent.

Provides clear, actionable error messages with suggested fixes.
"""

from typing import Optional


class FocusAgentError(Exception):
    """Base exception for all Focus Agent errors."""

    def __init__(
        self,
        message: str,
        suggestion: Optional[str] = None,
        exit_code: int = 1
    ):
        """Initialize the error.

        Args:
            message: Error message
            suggestion: Actionable fix suggestion
            exit_code: CLI exit code to use
        """
        super().__init__(message)
        self.message = message
        self.suggestion = suggestion
        self.exit_code = exit_code

    def __str__(self) -> str:
        """Format error message with suggestion if available."""
        if self.suggestion:
            return f"{self.message}\n\nSuggested fix: {self.suggestion}"
        return self.message


class NotInitializedError(FocusAgentError):
    """Raised when Focus Agent is not initialized in the current directory."""

    def __init__(
        self,
        message: str = "Focus Agent is not initialized in this directory.",
        suggestion: str = "Run `focus init` to initialize Focus Agent."
    ):
        super().__init__(message, suggestion, exit_code=1)


class ConfigurationError(FocusAgentError):
    """Raised when there's a problem with the configuration."""

    def __init__(
        self,
        message: str,
        suggestion: Optional[str] = None
    ):
        if suggestion is None:
            suggestion = "Check your .focus/config.yaml file for syntax errors."
        super().__init__(message, suggestion, exit_code=2)


class ValidationError(FocusAgentError):
    """Raised when content fails constitutional validation."""

    def __init__(
        self,
        message: str,
        violations: Optional[list[str]] = None,
        suggestion: Optional[str] = None
    ):
        """Initialize validation error.

        Args:
            message: Error message
            violations: List of specific violations detected
            suggestion: Actionable fix suggestion
        """
        self.violations = violations or []

        if suggestion is None:
            suggestion = (
                "The AI output violated constitutional principles. "
                "This has been automatically corrected. If issues persist, "
                "try rephrasing your question."
            )

        full_message = message
        if self.violations:
            full_message += "\n\nViolations:\n" + "\n".join(
                f"  - {v}" for v in self.violations
            )

        super().__init__(full_message, suggestion, exit_code=3)


class AIClientError(FocusAgentError):
    """Raised when there's an error with the AI client."""

    def __init__(
        self,
        message: str,
        error_type: str = "unknown",
        suggestion: Optional[str] = None
    ):
        """Initialize AI client error.

        Args:
            message: Error message
            error_type: Type of error (auth, network, rate_limit, model)
            suggestion: Actionable fix suggestion
        """
        self.error_type = error_type

        if suggestion is None:
            suggestion = _get_ai_error_suggestion(error_type)

        super().__init__(message, suggestion, exit_code=4)


def _get_ai_error_suggestion(error_type: str) -> str:
    """Get suggestion for AI error type.

    Args:
        error_type: Type of AI error

    Returns:
        Actionable suggestion string
    """
    suggestions = {
        "auth": (
            "Check your API key:\n"
            "  1. Ensure OPENAI_API_KEY or ANTHROPIC_API_KEY is set\n"
            "  2. Verify the key is valid and not expired\n"
            "  3. Run `focus init --api-key YOUR_KEY` to configure"
        ),
        "network": (
            "Check your network connection:\n"
            "  1. Verify internet connectivity\n"
            "  2. Check if the API endpoint is accessible\n"
            "  3. Try again in a few moments"
        ),
        "rate_limit": (
            "API rate limit reached:\n"
            "  1. Wait a few minutes before trying again\n"
            "  2. Consider upgrading your API plan for higher limits\n"
            "  3. Reduce frequency of requests"
        ),
        "model": (
            "AI model error:\n"
            "  1. Check if the model name in config is valid\n"
            "  2. Try a different model (e.g., gpt-4, claude-3-sonnet)\n"
            "  3. The model may be temporarily unavailable"
        ),
        "timeout": (
            "Request timed out:\n"
            "  1. The AI is taking longer than expected\n"
            "  2. Try again in a few moments\n"
            "  3. Consider using a faster model"
        ),
    }

    return suggestions.get(error_type, "Check your API configuration and try again.")


class PersonaError(FocusAgentError):
    """Raised when there's an error with persona management."""

    def __init__(
        self,
        message: str,
        persona_name: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """Initialize persona error.

        Args:
            message: Error message
            persona_name: Name of the problematic persona
            suggestion: Actionable fix suggestion
        """
        self.persona_name = persona_name

        if suggestion is None:
            suggestion = (
                "Check your persona file format:\n"
                "  1. Ensure the file starts with YAML frontmatter (---)\n"
                "  2. Include required fields: name, expertise, activation_keywords\n"
                "  3. See `focus persona list` for examples"
            )

        super().__init__(message, suggestion, exit_code=2)


class MemoryError(FocusAgentError):
    """Raised when there's an error with conversation memory."""

    def __init__(
        self,
        message: str,
        suggestion: Optional[str] = None
    ):
        if suggestion is None:
            suggestion = (
                "Check your memory file:\n"
                "  1. Verify .focus/memory.json is valid JSON\n"
                "  2. If corrupted, delete and run `focus init --force`\n"
                "  3. Check file permissions"
            )
        super().__init__(message, suggestion, exit_code=2)


class RollbackError(FocusAgentError):
    """Raised when there's an error with rollback operations."""

    def __init__(
        self,
        message: str,
        timeframe: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """Initialize rollback error.

        Args:
            message: Error message
            timeframe: The problematic timeframe specification
            suggestion: Actionable fix suggestion
        """
        self.timeframe = timeframe

        if suggestion is None:
            suggestion = (
                "Valid timeframe formats:\n"
                "  - Relative: '2w', '1 week', '5 days ago'\n"
                "  - Absolute: '2026-01-20'\n"
                "  - Run `focus history` to see available checkpoints"
            )

        super().__init__(message, suggestion, exit_code=2)
