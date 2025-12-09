"""Auditor Agent implementation."""

from typing import Dict, Any, Optional
from pathlib import Path
from .base_agent import BaseAgent


class AuditorAgent(BaseAgent):
    """Agent for auditing final analysis against quality framework."""

    def __init__(self, config_loader, llm_client=None):
        """Initialize Auditor Agent."""
        super().__init__('auditor', config_loader, llm_client)

        # Load quality framework
        self.quality_framework = None

    def load_quality_framework(self, framework_path: Path) -> str:
        """
        Load quality framework document.

        Args:
            framework_path: Path to quality framework file

        Returns:
            Quality framework content
        """
        framework_path = Path(framework_path)

        if not framework_path.exists():
            raise FileNotFoundError(f"Quality framework not found: {framework_path}")

        with open(framework_path, 'r', encoding='utf-8') as f:
            self.quality_framework = f.read()

        return self.quality_framework

    def analyze(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Audit final analysis against quality framework.

        Args:
            content: Final synthesis/analysis to audit (NOT the source document!)
            metadata: Optional metadata (document_name, framework_path, etc.)

        Returns:
            Audit results dictionary
        """
        metadata = metadata or {}

        # Load quality framework if not already loaded
        if self.quality_framework is None:
            framework_path = metadata.get('framework_path')
            if framework_path:
                self.load_quality_framework(framework_path)
            else:
                # Try to load from default location
                project_config = self.config_loader.get_project_config()
                default_path = project_config.get('pipeline', {}).get('audit', {}).get(
                    'quality_framework_path', 'data/input/quality_framework.md'
                )
                self.load_quality_framework(Path(default_path))

        if self.quality_framework is None:
            raise ValueError("Quality framework not loaded. Provide framework_path in metadata.")

        # Create user prompt
        user_prompt = self._create_user_prompt(content, metadata)

        # Generate audit
        audit = self.generate_response(user_prompt)

        # Create result
        result = {
            'metadata': self.create_metadata(
                document_name=metadata.get('document_name', 'Unknown'),
                framework_path=str(metadata.get('framework_path', 'Unknown')),
                analysis_length=len(content)
            ),
            'content': audit
        }

        return result

    def _create_user_prompt(self, final_analysis: str, metadata: Dict[str, Any]) -> str:
        """Create user prompt for audit."""
        prompt_parts = []

        prompt_parts.append("# Quality Audit Task\n\n")

        prompt_parts.append(
            "You are auditing the AI-GENERATED FINAL ANALYSIS against a quality framework. "
            "**IMPORTANT**: You are NOT auditing the original source document. "
            "You are auditing the quality of the analysis that was produced by the MADR Framework.\n\n"
        )

        # Add document info
        if 'document_name' in metadata:
            prompt_parts.append(f"**Document Analyzed**: {metadata['document_name']}\n\n")

        prompt_parts.append("---\n\n")

        # Add quality framework
        prompt_parts.append("## Quality Framework\n\n")
        prompt_parts.append(
            "The following quality framework defines the criteria you will use for your audit:\n\n"
        )
        prompt_parts.append(self.quality_framework)
        prompt_parts.append("\n\n---\n\n")

        # Add final analysis to be audited
        prompt_parts.append("## Final Analysis to Audit\n\n")
        prompt_parts.append(
            "Below is the AI-generated final analysis that you need to audit. "
            "Assess this analysis against each criterion in the quality framework:\n\n"
        )
        prompt_parts.append(final_analysis)
        prompt_parts.append("\n\n---\n\n")

        # Add instructions
        prompt_parts.append(
            "\n## Your Task\n\n"
            "Conduct a thorough audit of the FINAL ANALYSIS (not the source document) "
            "against each criterion in the quality framework. "
            "Follow the structure and guidelines in your system prompt.\n\n"
            "Remember:\n"
            "- Score each criterion: Fully Met / Partially Met / Not Met / Not Applicable\n"
            "- Provide evidence and justification for each score\n"
            "- Offer specific, actionable improvement recommendations\n"
            "- Focus on the quality of the AI-generated analysis\n"
        )

        return ''.join(prompt_parts)
