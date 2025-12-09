"""Chapter-level pipeline for running multiple agents per chapter."""

from pathlib import Path
from typing import Dict, Any, List
import logging

from ..agents import AnalyzerAgent, CriticOTAgent
from ..utils.config_loader import ConfigLoader


logger = logging.getLogger(__name__)


class ChapterPipeline:
    """Pipeline for processing a single chapter with multiple agents."""

    def __init__(self, config_loader: ConfigLoader):
        """
        Initialize chapter pipeline.

        Args:
            config_loader: Configuration loader instance
        """
        self.config_loader = config_loader
        self.agents = {}

        # Initialize agents
        self._initialize_agents()

    def _initialize_agents(self) -> None:
        """Initialize all enabled chapter-level agents."""
        enabled_agents = self.config_loader.get_enabled_agents('chapter_pipeline')

        for agent_name in enabled_agents:
            if agent_name == 'analyzer':
                self.agents[agent_name] = AnalyzerAgent(self.config_loader)
            elif agent_name == 'critic_ot':
                self.agents[agent_name] = CriticOTAgent(self.config_loader)
            # Add other agents as needed
            else:
                logger.warning(f"Unknown agent '{agent_name}' in chapter pipeline")

    def process_chapter(
        self,
        chapter_content: str,
        chapter_number: int,
        chapter_title: str,
        output_dir: Path
    ) -> Dict[str, Path]:
        """
        Process a single chapter with all enabled agents.

        Args:
            chapter_content: Content of the chapter
            chapter_number: Chapter number
            chapter_title: Chapter title
            output_dir: Directory to save results

        Returns:
            Dictionary mapping agent names to output file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        results = {}
        agent_outputs = {}

        logger.info(f"Processing Chapter {chapter_number}: {chapter_title}")

        # Process with each agent in order
        for agent_name, agent in self.agents.items():
            logger.info(f"  Running {agent_name} agent...")

            try:
                # Create metadata
                metadata = {
                    'chapter_number': chapter_number,
                    'chapter_title': chapter_title
                }

                # Add previous agent results to metadata if needed
                if agent_name == 'critic_ot' and 'analyzer' in agent_outputs:
                    metadata['analyzer_result'] = agent_outputs['analyzer'].get('content', '')

                # Run agent analysis
                result = agent.analyze(chapter_content, metadata)

                # Save result
                output_filename = f"chapter_{chapter_number:02d}.{agent_name}.md"
                output_path = output_dir / output_filename

                agent.save_result(result, output_path, format='markdown')

                results[agent_name] = output_path
                agent_outputs[agent_name] = result

                logger.info(f"  ✓ {agent_name} complete: {output_path}")

            except Exception as e:
                logger.error(f"  ✗ Error running {agent_name}: {e}")
                raise

        return results

    def process_all_chapters(
        self,
        chapters_dir: Path,
        output_dir: Path
    ) -> List[Dict[str, Any]]:
        """
        Process all chapters in a directory.

        Args:
            chapters_dir: Directory containing chapter files
            output_dir: Directory to save results

        Returns:
            List of result dictionaries per chapter
        """
        chapters_dir = Path(chapters_dir)
        output_dir = Path(output_dir)

        if not chapters_dir.exists():
            raise FileNotFoundError(f"Chapters directory not found: {chapters_dir}")

        # Find all chapter files
        chapter_files = sorted(chapters_dir.glob("chapter_*.md"))

        if not chapter_files:
            raise ValueError(f"No chapter files found in {chapters_dir}")

        logger.info(f"Found {len(chapter_files)} chapters to process")

        all_results = []

        for chapter_file in chapter_files:
            # Parse chapter number from filename
            chapter_num = int(chapter_file.stem.split('_')[1])

            # Load chapter content
            with open(chapter_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract title from first line (assuming markdown heading)
            lines = content.split('\n')
            title = lines[0].lstrip('#').strip() if lines else f"Chapter {chapter_num}"

            # Process chapter
            try:
                results = self.process_chapter(
                    chapter_content=content,
                    chapter_number=chapter_num,
                    chapter_title=title,
                    output_dir=output_dir
                )

                all_results.append({
                    'chapter_number': chapter_num,
                    'chapter_title': title,
                    'results': results
                })

            except Exception as e:
                logger.error(f"Failed to process chapter {chapter_num}: {e}")
                raise

        logger.info(f"✓ All {len(chapter_files)} chapters processed successfully")

        return all_results
