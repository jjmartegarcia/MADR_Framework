"""Synthesizer Agent implementation."""

from typing import Dict, Any, List
from pathlib import Path
from .base_agent import BaseAgent


class SynthesizerAgent(BaseAgent):
    """Agent for synthesizing all chapter analyses into document-wide analysis."""

    def __init__(self, config_loader, llm_client=None):
        """Initialize Synthesizer Agent."""
        super().__init__('synthesizer', config_loader, llm_client)

    def analyze(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Synthesize all chapter results into document-wide analysis.

        Args:
            content: Combined chapter results (not used directly, use metadata['chapter_results'])
            metadata: Must contain 'chapter_results' - list of all chapter analysis results

        Returns:
            Synthesis results dictionary
        """
        metadata = metadata or {}

        if 'chapter_results' not in metadata:
            raise ValueError("Synthesizer requires 'chapter_results' in metadata")

        chapter_results = metadata['chapter_results']

        # Create user prompt
        user_prompt = self._create_user_prompt(chapter_results, metadata)

        # Generate synthesis
        synthesis = self.generate_response(user_prompt)

        # Create result
        result = {
            'metadata': self.create_metadata(
                document_name=metadata.get('document_name', 'Unknown'),
                chapter_count=len(chapter_results),
                agents_synthesized=metadata.get('agents_synthesized', [])
            ),
            'content': synthesis
        }

        return result

    def _create_user_prompt(
        self,
        chapter_results: List[Dict[str, Any]],
        metadata: Dict[str, Any]
    ) -> str:
        """Create user prompt for synthesis."""
        prompt_parts = []

        prompt_parts.append("# Document-Wide Synthesis Task\n\n")
        prompt_parts.append(
            "You are synthesizing analyses from multiple agents across all chapters of a document. "
            "Create a coherent, document-wide analysis that reveals patterns, connections, and overarching themes.\n\n"
        )

        # Add document info
        if 'document_name' in metadata:
            prompt_parts.append(f"**Document**: {metadata['document_name']}\n")

        prompt_parts.append(f"**Total Chapters**: {len(chapter_results)}\n\n")

        prompt_parts.append("---\n\n")

        # Add each chapter's results
        for idx, chapter_data in enumerate(chapter_results, 1):
            chapter_meta = chapter_data.get('metadata', {})
            chapter_title = chapter_meta.get('chapter_title', f'Chapter {idx}')

            prompt_parts.append(f"## Chapter {idx}: {chapter_title}\n\n")

            # Add results from each agent for this chapter
            if 'agent_results' in chapter_data:
                for agent_name, agent_result in chapter_data['agent_results'].items():
                    prompt_parts.append(f"### {agent_name.upper()} Analysis\n\n")
                    prompt_parts.append(agent_result.get('content', ''))
                    prompt_parts.append("\n\n")

            prompt_parts.append("---\n\n")

        # Add instructions
        prompt_parts.append(
            "\n## Your Task\n\n"
            "Synthesize all the above chapter analyses into one coherent, document-wide analysis. "
            "Follow the structure and guidelines in your system prompt.\n\n"
            "Remember:\n"
            "- Identify cross-chapter themes and patterns\n"
            "- Reveal structural issues at the document level\n"
            "- Harmonize terminology and concepts\n"
            "- Provide actionable, prioritized recommendations\n"
            "- Create a unified narrative, not just a summary\n"
        )

        return ''.join(prompt_parts)

    def load_chapter_results(self, results_dir: Path) -> List[Dict[str, Any]]:
        """
        Load all chapter results from directory.

        Args:
            results_dir: Directory containing chapter result files

        Returns:
            List of chapter result dictionaries
        """
        results_dir = Path(results_dir)

        if not results_dir.exists():
            raise FileNotFoundError(f"Results directory not found: {results_dir}")

        chapter_results = []

        # Find all chapter result files (chapter_XX.*.md or .json)
        chapter_files = sorted(results_dir.glob("chapter_*.md"))

        # Group by chapter number
        chapters_dict = {}
        for filepath in chapter_files:
            # Parse filename: chapter_01.analyzer.md
            parts = filepath.stem.split('.')
            if len(parts) >= 2:
                chapter_id = parts[0]  # e.g., "chapter_01"
                agent_name = parts[1]  # e.g., "analyzer"

                if chapter_id not in chapters_dict:
                    chapters_dict[chapter_id] = {
                        'metadata': {'chapter_number': int(chapter_id.split('_')[1])},
                        'agent_results': {}
                    }

                # Load agent result
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                chapters_dict[chapter_id]['agent_results'][agent_name] = {
                    'content': content
                }

        # Convert to sorted list
        chapter_results = [
            chapters_dict[key]
            for key in sorted(chapters_dict.keys())
        ]

        return chapter_results
