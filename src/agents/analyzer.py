"""Analyzer Agent implementation."""

from typing import Dict, Any, Optional
from .base_agent import BaseAgent


class AnalyzerAgent(BaseAgent):
    """Agent for neutral content analysis."""

    def __init__(self, config_loader, llm_client=None):
        """Initialize Analyzer Agent."""
        super().__init__('analyzer', config_loader, llm_client)

    def analyze(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Perform neutral content analysis.

        Args:
            content: Chapter content to analyze
            metadata: Optional metadata (chapter_number, chapter_title, etc.)

        Returns:
            Analysis results dictionary
        """
        metadata = metadata or {}

        # Create user prompt
        user_prompt = self._create_user_prompt(content, metadata)

        # Generate analysis
        analysis = self.generate_response(user_prompt)

        # Create result
        result = {
            'metadata': self.create_metadata(
                chapter_number=metadata.get('chapter_number'),
                chapter_title=metadata.get('chapter_title'),
                content_length=len(content)
            ),
            'content': analysis
        }

        return result

    def _create_user_prompt(self, content: str, metadata: Dict[str, Any]) -> str:
        """Create user prompt for analysis."""
        prompt_parts = []

        # Add chapter info if available
        if 'chapter_number' in metadata:
            prompt_parts.append(f"Chapter {metadata['chapter_number']}")

        if 'chapter_title' in metadata:
            prompt_parts.append(f"Title: {metadata['chapter_title']}")

        if prompt_parts:
            prompt_parts.append("\n---\n")

        # Add content
        prompt_parts.append("Please analyze the following chapter content:\n\n")
        prompt_parts.append(content)
        prompt_parts.append("\n\n---\n\n")
        prompt_parts.append(
            "Provide a structured analysis following the format specified in your system prompt."
        )

        return ''.join(prompt_parts)
