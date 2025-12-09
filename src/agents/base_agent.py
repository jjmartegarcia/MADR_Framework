"""Base agent class for all MADR agents."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

from ..utils.llm_client import LLMClient, load_prompt
from ..utils.config_loader import ConfigLoader


class BaseAgent(ABC):
    """Base class for all MADR agents."""

    def __init__(
        self,
        agent_name: str,
        config_loader: ConfigLoader,
        llm_client: Optional[LLMClient] = None
    ):
        """
        Initialize base agent.

        Args:
            agent_name: Name of the agent (must match config)
            config_loader: Configuration loader instance
            llm_client: Optional LLM client (will be created if not provided)
        """
        self.agent_name = agent_name
        self.config_loader = config_loader
        self.agent_config = config_loader.get_agent_config(agent_name)

        # Initialize LLM client if not provided
        if llm_client is None:
            llm_config = config_loader.get_llm_config(agent_name)
            provider = llm_config.get('default_provider', 'anthropic')
            provider_config = llm_config.get('providers', {}).get(provider, {})

            self.llm_client = LLMClient(provider, provider_config)
        else:
            self.llm_client = llm_client

        # Load system prompt
        prompt_file = self.agent_config.get('prompt_file')
        if prompt_file:
            prompts_dir = config_loader.get_paths().get('prompts', Path('prompts/agents'))
            self.system_prompt = load_prompt(prompts_dir / prompt_file)
        else:
            self.system_prompt = ""

    @abstractmethod
    def analyze(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze content and return results.

        Args:
            content: Content to analyze
            metadata: Optional metadata about the content

        Returns:
            Analysis results as dictionary
        """
        pass

    def generate_response(
        self,
        user_prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate response using LLM.

        Args:
            user_prompt: User prompt content
            model: Optional model override
            temperature: Optional temperature override
            max_tokens: Optional max_tokens override

        Returns:
            Generated response text
        """
        # Get LLM config from agent config
        llm_config = self.agent_config.get('llm', {})

        model = model or llm_config.get('model')
        temperature = temperature if temperature is not None else llm_config.get('temperature')
        max_tokens = max_tokens or llm_config.get('max_tokens')

        return self.llm_client.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )

    def save_result(
        self,
        result: Dict[str, Any],
        output_path: Path,
        format: str = "markdown"
    ) -> Path:
        """
        Save analysis result to file.

        Args:
            result: Analysis result dictionary
            output_path: Path to save result
            format: Output format (markdown, json)

        Returns:
            Path to saved file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == "markdown":
            self._save_markdown(result, output_path)
        elif format == "json":
            self._save_json(result, output_path)
        else:
            raise ValueError(f"Unsupported output format: {format}")

        return output_path

    def _save_markdown(self, result: Dict[str, Any], output_path: Path) -> None:
        """Save result as markdown."""
        with open(output_path, 'w', encoding='utf-8') as f:
            # Write metadata
            metadata = result.get('metadata', {})
            f.write(f"# {self.agent_config.get('name', self.agent_name)}\n\n")

            if metadata:
                f.write("## Metadata\n\n")
                for key, value in metadata.items():
                    f.write(f"- **{key}**: {value}\n")
                f.write("\n---\n\n")

            # Write main content
            content = result.get('content', '')
            f.write(content)

    def _save_json(self, result: Dict[str, Any], output_path: Path) -> None:
        """Save result as JSON."""
        import json

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

    def create_metadata(
        self,
        chapter_number: Optional[int] = None,
        chapter_title: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create standard metadata dictionary.

        Args:
            chapter_number: Optional chapter number
            chapter_title: Optional chapter title
            **kwargs: Additional metadata fields

        Returns:
            Metadata dictionary
        """
        metadata = {
            'agent': self.agent_name,
            'agent_version': '1.0.0',
            'timestamp': datetime.now().isoformat(),
        }

        if chapter_number is not None:
            metadata['chapter_number'] = chapter_number

        if chapter_title is not None:
            metadata['chapter_title'] = chapter_title

        metadata.update(kwargs)

        return metadata
