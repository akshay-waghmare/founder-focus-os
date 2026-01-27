"""AI client abstraction for Focus Agent.

Provides a unified interface for OpenAI, Anthropic, and GitHub Copilot clients
with retry logic and error handling.
"""

import os
import time
from abc import ABC, abstractmethod
from typing import Optional

from pydantic import BaseModel

from focus_agent.utils.errors import AIClientError


class Message(BaseModel):
    """A message in a conversation with the AI."""

    role: str  # "system", "user", or "assistant"
    content: str


class AIClient(ABC):
    """Abstract base class for AI clients."""

    @abstractmethod
    def generate(
        self,
        messages: list[Message],
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """Generate a response from the AI.

        Args:
            messages: List of conversation messages
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0-1)

        Returns:
            Generated text response

        Raises:
            AIClientError: On API errors
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the client is properly configured.

        Returns:
            True if API key is set and valid
        """
        pass


class OpenAIClient(AIClient):
    """OpenAI API client with retry logic."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4",
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize OpenAI client.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name to use
            max_retries: Maximum retry attempts
            retry_delay: Base delay between retries (exponential backoff)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self._client = None

    def _get_client(self):
        """Get or create the OpenAI client."""
        if self._client is None:
            if not self.api_key:
                raise AIClientError(
                    "OpenAI API key not configured",
                    error_type="auth",
                )
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise AIClientError(
                    "OpenAI package not installed",
                    error_type="model",
                    suggestion="Run: pip install openai"
                )
        return self._client

    def generate(
        self,
        messages: list[Message],
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """Generate a response using OpenAI.

        Args:
            messages: Conversation messages
            max_tokens: Maximum response tokens
            temperature: Sampling temperature

        Returns:
            Generated text

        Raises:
            AIClientError: On API errors
        """
        client = self._get_client()

        # Convert to OpenAI format
        openai_messages = [
            {"role": m.role, "content": m.content}
            for m in messages
        ]

        last_error = None
        for attempt in range(self.max_retries):
            try:
                response = client.chat.completions.create(
                    model=self.model,
                    messages=openai_messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                return response.choices[0].message.content or ""

            except Exception as e:
                last_error = e
                error_str = str(e).lower()

                # Determine error type
                if "authentication" in error_str or "api key" in error_str:
                    raise AIClientError(str(e), error_type="auth")
                elif "rate limit" in error_str or "rate_limit" in error_str:
                    error_type = "rate_limit"
                elif "timeout" in error_str:
                    error_type = "timeout"
                elif "connection" in error_str or "network" in error_str:
                    error_type = "network"
                else:
                    error_type = "model"

                # Don't retry auth errors
                if error_type == "auth":
                    raise AIClientError(str(e), error_type=error_type)

                # Exponential backoff
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)

        raise AIClientError(
            f"Failed after {self.max_retries} attempts: {last_error}",
            error_type="network"
        )

    def is_available(self) -> bool:
        """Check if OpenAI client is configured."""
        return bool(self.api_key)


class AnthropicClient(AIClient):
    """Anthropic API client with retry logic."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-3-sonnet-20240229",
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize Anthropic client.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Model name to use
            max_retries: Maximum retry attempts
            retry_delay: Base delay between retries
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self._client = None

    def _get_client(self):
        """Get or create the Anthropic client."""
        if self._client is None:
            if not self.api_key:
                raise AIClientError(
                    "Anthropic API key not configured",
                    error_type="auth",
                )
            try:
                from anthropic import Anthropic
                self._client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise AIClientError(
                    "Anthropic package not installed",
                    error_type="model",
                    suggestion="Run: pip install anthropic"
                )
        return self._client

    def generate(
        self,
        messages: list[Message],
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """Generate a response using Anthropic.

        Args:
            messages: Conversation messages
            max_tokens: Maximum response tokens
            temperature: Sampling temperature

        Returns:
            Generated text

        Raises:
            AIClientError: On API errors
        """
        client = self._get_client()

        # Separate system message from conversation
        system_message = ""
        conversation_messages = []

        for m in messages:
            if m.role == "system":
                system_message = m.content
            else:
                conversation_messages.append({
                    "role": m.role,
                    "content": m.content
                })

        last_error = None
        for attempt in range(self.max_retries):
            try:
                response = client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system_message,
                    messages=conversation_messages,
                )
                return response.content[0].text

            except Exception as e:
                last_error = e
                error_str = str(e).lower()

                # Determine error type
                if "authentication" in error_str or "api key" in error_str:
                    raise AIClientError(str(e), error_type="auth")
                elif "rate limit" in error_str:
                    error_type = "rate_limit"
                elif "timeout" in error_str:
                    error_type = "timeout"
                elif "connection" in error_str or "network" in error_str:
                    error_type = "network"
                else:
                    error_type = "model"

                # Don't retry auth errors
                if error_type == "auth":
                    raise AIClientError(str(e), error_type=error_type)

                # Exponential backoff
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)

        raise AIClientError(
            f"Failed after {self.max_retries} attempts: {last_error}",
            error_type="network"
        )

    def is_available(self) -> bool:
        """Check if Anthropic client is configured."""
        return bool(self.api_key)


class CopilotClient(AIClient):
    """GitHub Copilot SDK client.
    
    Uses the official github-copilot-sdk package to interact with GitHub Copilot.
    Requires GitHub Copilot CLI to be installed and authenticated via `gh auth login`.
    No separate API key required - uses your GitHub Copilot subscription.
    """

    def __init__(
        self,
        model: str = "gpt-5",
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize Copilot client.

        Args:
            model: Model name to use (gpt-5, claude-sonnet-4.5, etc.)
            max_retries: Maximum retry attempts
            retry_delay: Base delay between retries
        """
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    def generate(
        self,
        messages: list[Message],
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """Generate a response using GitHub Copilot SDK.

        Args:
            messages: Conversation messages
            max_tokens: Maximum response tokens
            temperature: Sampling temperature (note: not all models support this)

        Returns:
            Generated text

        Raises:
            AIClientError: On API errors
        """
        import asyncio
        
        try:
            from copilot import CopilotClient as SDKClient
        except ImportError:
            raise AIClientError(
                "GitHub Copilot SDK not installed",
                error_type="model",
                suggestion="Run: pip install git+https://github.com/github/copilot-sdk.git#subdirectory=python"
            )

        # Build the prompt from messages
        # Combine system message and user messages into a single prompt
        system_msg = ""
        user_prompt = ""
        
        for m in messages:
            if m.role == "system":
                system_msg = m.content
            elif m.role == "user":
                user_prompt += m.content + "\n"
            elif m.role == "assistant":
                # Include previous assistant responses for context
                user_prompt += f"Previous response: {m.content}\n"
        
        # Create the full prompt with system context
        full_prompt = f"{system_msg}\n\n{user_prompt}".strip()

        async def _generate() -> str:
            """Async implementation using the Copilot SDK."""
            client = SDKClient()
            
            try:
                await client.start()
                
                # Create a session with the specified model
                session = await client.create_session({"model": self.model})
                
                # Send message and wait for response
                response = await session.send_and_wait(
                    {"prompt": full_prompt},
                    timeout=120.0  # 2 minute timeout
                )
                
                # Extract content from response
                if response and hasattr(response, 'data') and hasattr(response.data, 'content'):
                    return response.data.content or ""
                elif response:
                    return str(response)
                else:
                    return ""
                    
            finally:
                try:
                    await client.stop()
                except Exception:
                    pass  # Ignore cleanup errors

        last_error = None
        for attempt in range(self.max_retries):
            try:
                # Run the async function
                result = asyncio.run(_generate())
                return result

            except Exception as e:
                last_error = e
                error_str = str(e).lower()

                # Determine error type
                if "authentication" in error_str or "not authenticated" in error_str or "auth" in error_str:
                    raise AIClientError(
                        "GitHub Copilot authentication failed. Make sure you're signed in.",
                        error_type="auth",
                        suggestion="Run: gh auth login"
                    )
                elif "rate limit" in error_str:
                    error_type = "rate_limit"
                elif "timeout" in error_str:
                    error_type = "timeout"
                elif "connection" in error_str or "network" in error_str:
                    error_type = "network"
                else:
                    error_type = "model"

                # Don't retry auth errors
                if error_type == "auth":
                    raise

                # Exponential backoff
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)

        raise AIClientError(
            f"Copilot failed after {self.max_retries} attempts: {last_error}",
            error_type="network"
        )

    def is_available(self) -> bool:
        """Check if Copilot SDK is available.
        
        Copilot uses GitHub authentication (via gh CLI).
        """
        try:
            from copilot import CopilotClient as SDKClient
            return True
        except ImportError:
            return False


def get_ai_client(
    provider: str = "openai",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
) -> AIClient:
    """Factory function to get an AI client.

    Args:
        provider: AI provider ("openai", "anthropic", or "copilot")
        model: Model name (uses provider default if not specified)
        api_key: API key (uses environment variable if not specified, not needed for copilot)

    Returns:
        Configured AIClient instance

    Raises:
        AIClientError: If provider is unknown
    """
    provider_lower = provider.lower()

    if provider_lower == "openai":
        return OpenAIClient(
            api_key=api_key,
            model=model or "gpt-4",
        )
    elif provider_lower == "anthropic":
        return AnthropicClient(
            api_key=api_key,
            model=model or "claude-3-sonnet-20240229",
        )
    elif provider_lower == "copilot":
        return CopilotClient(
            model=model or "gpt-4o",
        )
    else:
        raise AIClientError(
            f"Unknown AI provider: {provider}",
            error_type="model",
            suggestion="Supported providers: openai, anthropic, copilot"
        )
