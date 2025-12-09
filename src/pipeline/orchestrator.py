"""Main orchestrator for the complete MADR pipeline."""

from pathlib import Path
from typing import Optional, Dict, Any
import logging

from ..utils.config_loader import ConfigLoader
from ..utils.document_loader import DocumentLoader, DocumentSplitter
from .chapter_pipeline import ChapterPipeline
from .document_pipeline import DocumentPipeline


logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """Orchestrates the complete MADR Framework pipeline."""

    def __init__(self, config_dir: str = "config"):
        """
        Initialize pipeline orchestrator.

        Args:
            config_dir: Directory containing configuration files
        """
        # Load configuration
        self.config_loader = ConfigLoader(config_dir)
        self.config_loader.load_all()

        # Ensure paths exist
        self.config_loader.ensure_paths_exist()

        # Get paths
        self.paths = self.config_loader.get_paths()

        # Initialize components
        self.document_loader = DocumentLoader()
        self.chapter_pipeline = ChapterPipeline(self.config_loader)
        self.document_pipeline = DocumentPipeline(self.config_loader)

        # Setup logging
        self._setup_logging()

    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        log_config = self.config_loader.get_project_config().get('logging', {})

        level = getattr(logging, log_config.get('level', 'INFO'))
        log_format = log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        # Configure root logger
        logging.basicConfig(
            level=level,
            format=log_format
        )

        # Setup file logging if configured
        log_file = log_config.get('file')
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(log_path)
            file_handler.setLevel(level)
            file_handler.setFormatter(logging.Formatter(log_format))

            logging.getLogger().addHandler(file_handler)

    def run_full_pipeline(
        self,
        document_path: Path,
        quality_framework_path: Optional[Path] = None,
        document_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run the complete MADR pipeline: load, split, analyze, synthesize, audit.

        Args:
            document_path: Path to source document
            quality_framework_path: Optional path to quality framework (uses config default if not provided)
            document_name: Optional document name (uses filename if not provided)

        Returns:
            Dictionary with all output paths and metadata
        """
        document_path = Path(document_path)

        if document_name is None:
            document_name = document_path.stem

        logger.info(f"Starting MADR pipeline for: {document_name}")
        logger.info("=" * 60)

        results = {
            'document_name': document_name,
            'document_path': str(document_path)
        }

        # Step 1: Load document
        logger.info("Step 1: Loading document...")
        content = self.document_loader.load(document_path)
        logger.info(f"✓ Document loaded: {len(content)} characters")

        # Step 2: Split into chapters
        logger.info("\nStep 2: Splitting document into chapters...")
        doc_config = self.config_loader.get_project_config().get('document', {})
        split_config = doc_config.get('splitting', {})

        splitter = DocumentSplitter(
            method=split_config.get('method', 'heading_based'),
            heading_levels=split_config.get('heading_levels', [1, 2]),
            min_chapter_length=split_config.get('min_chapter_length', 500),
            max_chapter_length=split_config.get('max_chapter_length', 10000)
        )

        chapters = splitter.split(content)
        logger.info(f"✓ Document split into {len(chapters)} chapters")

        # Save chapters
        chapters_dir = self.paths['intermediate'] / 'chapters'
        chapter_paths = splitter.save_chapters(chapters, chapters_dir)
        logger.info(f"✓ Chapters saved to {chapters_dir}")

        results['chapters'] = [str(p) for p in chapter_paths]

        # Step 3: Process chapters with multi-agent pipeline
        logger.info("\nStep 3: Processing chapters with multi-agent pipeline...")
        results_dir = self.paths['intermediate'] / 'chapter_results'

        chapter_results = self.chapter_pipeline.process_all_chapters(
            chapters_dir=chapters_dir,
            output_dir=results_dir
        )

        results['chapter_results'] = chapter_results

        # Step 4: Synthesize document-wide analysis
        logger.info("\nStep 4: Synthesizing document-wide analysis...")
        output_dir = self.paths['output']

        synthesis_path = self.document_pipeline.synthesize(
            chapter_results_dir=results_dir,
            output_path=output_dir / "full_analysis.md",
            document_name=document_name
        )

        results['synthesis'] = str(synthesis_path)

        # Step 5: Audit against quality framework
        logger.info("\nStep 5: Auditing against quality framework...")

        if quality_framework_path is None:
            # Use default from config
            pipeline_config = self.config_loader.get_project_config().get('pipeline', {})
            default_path = pipeline_config.get('audit', {}).get(
                'quality_framework_path',
                'data/input/quality_framework.md'
            )
            quality_framework_path = Path(default_path)

        audit_path = self.document_pipeline.audit(
            final_analysis_path=synthesis_path,
            quality_framework_path=quality_framework_path,
            output_path=output_dir / "audit_report.md",
            document_name=document_name
        )

        results['audit'] = str(audit_path)

        # Complete
        logger.info("\n" + "=" * 60)
        logger.info("✓ MADR Pipeline Complete!")
        logger.info(f"  - Chapters processed: {len(chapters)}")
        logger.info(f"  - Final analysis: {synthesis_path}")
        logger.info(f"  - Audit report: {audit_path}")
        logger.info("=" * 60)

        return results

    def run_chapter_analysis_only(
        self,
        document_path: Path,
        document_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run only the chapter analysis phase (skip synthesis and audit).

        Args:
            document_path: Path to source document
            document_name: Optional document name

        Returns:
            Dictionary with chapter analysis results
        """
        document_path = Path(document_path)

        if document_name is None:
            document_name = document_path.stem

        logger.info(f"Starting chapter analysis for: {document_name}")

        # Load and split
        content = self.document_loader.load(document_path)

        doc_config = self.config_loader.get_project_config().get('document', {})
        split_config = doc_config.get('splitting', {})

        splitter = DocumentSplitter(
            method=split_config.get('method', 'heading_based'),
            heading_levels=split_config.get('heading_levels', [1, 2]),
            min_chapter_length=split_config.get('min_chapter_length', 500),
            max_chapter_length=split_config.get('max_chapter_length', 10000)
        )

        chapters = splitter.split(content)
        chapters_dir = self.paths['intermediate'] / 'chapters'
        splitter.save_chapters(chapters, chapters_dir)

        # Process chapters
        results_dir = self.paths['intermediate'] / 'chapter_results'
        chapter_results = self.chapter_pipeline.process_all_chapters(
            chapters_dir=chapters_dir,
            output_dir=results_dir
        )

        logger.info("✓ Chapter analysis complete")

        return {
            'document_name': document_name,
            'chapters': len(chapters),
            'results_dir': str(results_dir)
        }

    def run_synthesis_and_audit_only(
        self,
        chapter_results_dir: Optional[Path] = None,
        quality_framework_path: Optional[Path] = None,
        document_name: str = "Unknown Document"
    ) -> Dict[str, Path]:
        """
        Run only synthesis and audit phases (assuming chapters already processed).

        Args:
            chapter_results_dir: Directory with chapter results (uses default if not provided)
            quality_framework_path: Path to quality framework (uses default if not provided)
            document_name: Name of the document

        Returns:
            Dictionary with synthesis and audit output paths
        """
        logger.info("Starting synthesis and audit...")

        if chapter_results_dir is None:
            chapter_results_dir = self.paths['intermediate'] / 'chapter_results'

        if quality_framework_path is None:
            pipeline_config = self.config_loader.get_project_config().get('pipeline', {})
            default_path = pipeline_config.get('audit', {}).get(
                'quality_framework_path',
                'data/input/quality_framework.md'
            )
            quality_framework_path = Path(default_path)

        output_dir = self.paths['output']

        results = self.document_pipeline.run_full_pipeline(
            chapter_results_dir=chapter_results_dir,
            quality_framework_path=quality_framework_path,
            output_dir=output_dir,
            document_name=document_name
        )

        return results
