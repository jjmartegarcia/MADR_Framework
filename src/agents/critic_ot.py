"""Custodian of Technical Integrity (OT Critic) Agent implementation."""

from typing import Dict, Any, Optional
from .base_agent import BaseAgent


class CriticOTAgent(BaseAgent):
    """Agent for critical analysis from OT/Technical perspective."""

    def __init__(self, config_loader, llm_client=None):
        """Initialize Critic OT Agent."""
        super().__init__('critic_ot', config_loader, llm_client)

    def analyze(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Perform critical analysis from OT/Technical perspective.

        Args:
            content: Chapter content to analyze
            metadata: Optional metadata (chapter_number, chapter_title, analyzer_result, etc.)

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
        """Create user prompt for critical analysis."""
        prompt_parts = []

        # Add chapter info if available
        if 'chapter_number' in metadata:
            prompt_parts.append(f"Chapter {metadata['chapter_number']}")

        if 'chapter_title' in metadata:
            prompt_parts.append(f"Title: {metadata['chapter_title']}")

        if prompt_parts:
            prompt_parts.append("\n---\n")

        # Add analyzer result if available for context
        if 'analyzer_result' in metadata:
            prompt_parts.append("\n## Previous Neutral Analysis\n\n")
            prompt_parts.append(metadata['analyzer_result'])
            prompt_parts.append("\n\n---\n\n")

        # Add content
        prompt_parts.append("Please analyze the following chapter content from the OT/Technical perspective:\n\n")
        prompt_parts.append(content)
        prompt_parts.append("\n\n---\n\n")
        prompt_parts.append(
            "Provide a critical analysis following the format specified in your system prompt. "
            "Focus on protecting OT/Technical/Asset Management interests."
        )

        return ''.join(prompt_parts)
