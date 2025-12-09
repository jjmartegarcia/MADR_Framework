"""LLM client for interacting with various language model providers."""

import os
from typing import Dict, Any, Optional
from pathlib import Path


class LLMClient:
    """Client for interacting with LLM providers."""

    def __init__(self, provider: str, config: Dict[str, Any]):
        """
        Initialize LLM client.

        Args:
            provider: Provider name (openai, anthropic, azure, local)
            config: Provider configuration
        """
        self.provider = provider
        self.config = config
        self.client = None

        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the appropriate provider client."""
        if self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "openai":
            self._init_openai()
        elif self.provider == "azure":
            self._init_azure()
        elif self.provider == "local":
            self._init_local()
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _init_anthropic(self) -> None:
        """Initialize Anthropic client."""
        try:
            import anthropic
        except ImportError:
            raise ImportError(
                "Anthropic support requires 'anthropic' library. "
                "Install with: pip install anthropic"
            )

        api_key_env = self.config.get('api_key_env', 'ANTHROPIC_API_KEY')
        api_key = os.getenv(api_key_env)

        if not api_key:
            raise ValueError(f"Environment variable {api_key_env} not set")

        self.client = anthropic.Anthropic(api_key=api_key)

    def _init_openai(self) -> None:
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "OpenAI support requires 'openai' library. "
                "Install with: pip install openai"
            )

        api_key_env = self.config.get('api_key_env', 'OPENAI_API_KEY')
        api_key = os.getenv(api_key_env)

        if not api_key:
            raise ValueError(f"Environment variable {api_key_env} not set")

        self.client = OpenAI(api_key=api_key)

    def _init_azure(self) -> None:
        """Initialize Azure OpenAI client."""
        try:
            from openai import AzureOpenAI
        except ImportError:
            raise ImportError(
                "Azure OpenAI support requires 'openai' library. "
                "Install with: pip install openai"
            )

        api_key_env = self.config.get('api_key_env', 'AZURE_OPENAI_API_KEY')
        endpoint_env = self.config.get('endpoint_env', 'AZURE_OPENAI_ENDPOINT')

        api_key = os.getenv(api_key_env)
        endpoint = os.getenv(endpoint_env)

        if not api_key or not endpoint:
            raise ValueError(
                f"Environment variables {api_key_env} and {endpoint_env} must be set"
            )

        self.client = AzureOpenAI(
            api_key=api_key,
            api_version=self.config.get('api_version', '2024-02-15-preview'),
            azure_endpoint=endpoint
        )

    def _init_local(self) -> None:
        """Initialize local LLM client (e.g., Ollama)."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "Local LLM support requires 'openai' library. "
                "Install with: pip install openai"
            )

        base_url = self.config.get('base_url', 'http://localhost:11434')
        self.client = OpenAI(
            base_url=base_url,
            api_key="not-needed"  # Local models don't need API key
        )

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text using the LLM.

        Args:
            system_prompt: System prompt defining agent behavior
            user_prompt: User prompt with content to analyze
            model: Model name (uses config default if not specified)
            temperature: Temperature setting (uses config default if not specified)
            max_tokens: Max tokens (uses config default if not specified)

        Returns:
            Generated text response
        """
        # Use config defaults if not specified
        model = model or self.config.get('default_model')
        temperature = temperature if temperature is not None else self.config.get('temperature', 0.7)
        max_tokens = max_tokens or self.config.get('max_tokens', 4096)

        if self.provider == "anthropic":
            return self._generate_anthropic(system_prompt, user_prompt, model, temperature, max_tokens)
        elif self.provider in ["openai", "azure", "local"]:
            return self._generate_openai_compatible(system_prompt, user_prompt, model, temperature, max_tokens)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _generate_anthropic(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate using Anthropic API."""
        response = self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        return response.content[0].text

    def _generate_openai_compatible(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate using OpenAI-compatible API."""
        response = self.client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )

        return response.choices[0].message.content


def load_prompt(prompt_file: Path) -> str:
    """
    Load a prompt from file.

    Args:
        prompt_file: Path to prompt file

    Returns:
        Prompt content as string
    """
    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")

    with open(prompt_file, 'r', encoding='utf-8') as f:
        return f.read()
