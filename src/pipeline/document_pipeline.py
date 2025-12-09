"""Document-level pipeline for synthesis and auditing."""

from pathlib import Path
from typing import Dict, Any
import logging

from ..agents import SynthesizerAgent, AuditorAgent
from ..utils.config_loader import ConfigLoader


logger = logging.getLogger(__name__)


class DocumentPipeline:
    """Pipeline for document-level processing (synthesis and audit)."""

    def __init__(self, config_loader: ConfigLoader):
        """
        Initialize document pipeline.

        Args:
            config_loader: Configuration loader instance
        """
        self.config_loader = config_loader

        # Initialize agents
        self.synthesizer = SynthesizerAgent(config_loader)
        self.auditor = AuditorAgent(config_loader)

    def synthesize(
        self,
        chapter_results_dir: Path,
        output_path: Path,
        document_name: str = "Unknown Document"
    ) -> Path:
        """
        Synthesize all chapter results into document-wide analysis.

        Args:
            chapter_results_dir: Directory containing chapter analysis results
            output_path: Path to save synthesis result
            document_name: Name of the document being analyzed

        Returns:
            Path to saved synthesis file
        """
        logger.info("Starting document synthesis...")

        # Load all chapter results
        chapter_results = self.synthesizer.load_chapter_results(chapter_results_dir)

        logger.info(f"Loaded results for {len(chapter_results)} chapters")

        # Create metadata
        metadata = {
            'document_name': document_name,
            'chapter_results': chapter_results,
            'agents_synthesized': list(
                chapter_results[0]['agent_results'].keys()
            ) if chapter_results else []
        }

        # Run synthesis
        logger.info("Running synthesizer agent...")
        result = self.synthesizer.analyze(content="", metadata=metadata)

        # Save result
        output_path = Path(output_path)
        self.synthesizer.save_result(result, output_path, format='markdown')

        logger.info(f"✓ Synthesis complete: {output_path}")

        return output_path

    def audit(
        self,
        final_analysis_path: Path,
        quality_framework_path: Path,
        output_path: Path,
        document_name: str = "Unknown Document"
    ) -> Path:
        """
        Audit final analysis against quality framework.

        Args:
            final_analysis_path: Path to synthesis/final analysis file
            quality_framework_path: Path to quality framework document
            output_path: Path to save audit result
            document_name: Name of the document being analyzed

        Returns:
            Path to saved audit file
        """
        logger.info("Starting quality audit...")

        # Load final analysis
        with open(final_analysis_path, 'r', encoding='utf-8') as f:
            final_analysis = f.read()

        logger.info(f"Loaded final analysis from {final_analysis_path}")

        # Create metadata
        metadata = {
            'document_name': document_name,
            'framework_path': quality_framework_path
        }

        # Run audit
        logger.info("Running auditor agent...")
        result = self.auditor.analyze(final_analysis, metadata=metadata)

        # Save result
        output_path = Path(output_path)
        self.auditor.save_result(result, output_path, format='markdown')

        logger.info(f"✓ Audit complete: {output_path}")

        return output_path

    def run_full_pipeline(
        self,
        chapter_results_dir: Path,
        quality_framework_path: Path,
        output_dir: Path,
        document_name: str = "Unknown Document"
    ) -> Dict[str, Path]:
        """
        Run full document pipeline: synthesis + audit.

        Args:
            chapter_results_dir: Directory containing chapter analysis results
            quality_framework_path: Path to quality framework document
            output_dir: Directory to save output files
            document_name: Name of the document being analyzed

        Returns:
            Dictionary with 'synthesis' and 'audit' output paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        results = {}

        # Run synthesis
        synthesis_path = output_dir / "full_analysis.md"
        results['synthesis'] = self.synthesize(
            chapter_results_dir=chapter_results_dir,
            output_path=synthesis_path,
            document_name=document_name
        )

        # Run audit
        audit_path = output_dir / "audit_report.md"
        results['audit'] = self.audit(
            final_analysis_path=synthesis_path,
            quality_framework_path=quality_framework_path,
            output_path=audit_path,
            document_name=document_name
        )

        logger.info("✓ Document pipeline complete")

        return results
