#!/usr/bin/env python3
"""
MADR Framework Command Line Interface

Multi-Agent Document Review & Audit Framework
"""

import argparse
import sys
from pathlib import Path

from src.pipeline.orchestrator import PipelineOrchestrator


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MADR Framework - Multi-Agent Document Review & Audit Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full pipeline
  python madr_cli.py run document.md --framework quality_framework.md

  # Run only chapter analysis
  python madr_cli.py analyze document.md

  # Run only synthesis and audit (after chapter analysis)
  python madr_cli.py synthesize --name "My Document"

  # Custom configuration directory
  python madr_cli.py run document.md --config custom_config/
        """
    )

    parser.add_argument(
        '--config',
        type=str,
        default='config',
        help='Path to configuration directory (default: config)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Full pipeline command
    run_parser = subparsers.add_parser(
        'run',
        help='Run complete MADR pipeline (load, split, analyze, synthesize, audit)'
    )
    run_parser.add_argument(
        'document',
        type=str,
        help='Path to source document (supports .md, .txt, .pdf, .docx)'
    )
    run_parser.add_argument(
        '--framework',
        type=str,
        help='Path to quality framework document (optional, uses config default if not provided)'
    )
    run_parser.add_argument(
        '--name',
        type=str,
        help='Document name (optional, uses filename if not provided)'
    )

    # Chapter analysis only
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='Run only chapter analysis (skip synthesis and audit)'
    )
    analyze_parser.add_argument(
        'document',
        type=str,
        help='Path to source document'
    )
    analyze_parser.add_argument(
        '--name',
        type=str,
        help='Document name (optional)'
    )

    # Synthesis and audit only
    synth_parser = subparsers.add_parser(
        'synthesize',
        help='Run only synthesis and audit (requires prior chapter analysis)'
    )
    synth_parser.add_argument(
        '--results-dir',
        type=str,
        help='Path to chapter results directory (optional, uses default if not provided)'
    )
    synth_parser.add_argument(
        '--framework',
        type=str,
        help='Path to quality framework document (optional, uses config default if not provided)'
    )
    synth_parser.add_argument(
        '--name',
        type=str,
        default='Unknown Document',
        help='Document name'
    )

    # Parse arguments
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    try:
        # Initialize orchestrator
        print(f"Initializing MADR Framework (config: {args.config})...")
        orchestrator = PipelineOrchestrator(config_dir=args.config)

        # Execute command
        if args.command == 'run':
            # Full pipeline
            document_path = Path(args.document)
            framework_path = Path(args.framework) if args.framework else None

            results = orchestrator.run_full_pipeline(
                document_path=document_path,
                quality_framework_path=framework_path,
                document_name=args.name
            )

            print("\n✓ Pipeline complete!")
            print(f"  Final analysis: {results['synthesis']}")
            print(f"  Audit report: {results['audit']}")

        elif args.command == 'analyze':
            # Chapter analysis only
            document_path = Path(args.document)

            results = orchestrator.run_chapter_analysis_only(
                document_path=document_path,
                document_name=args.name
            )

            print("\n✓ Chapter analysis complete!")
            print(f"  Chapters processed: {results['chapters']}")
            print(f"  Results saved to: {results['results_dir']}")

        elif args.command == 'synthesize':
            # Synthesis and audit only
            results_dir = Path(args.results_dir) if args.results_dir else None
            framework_path = Path(args.framework) if args.framework else None

            results = orchestrator.run_synthesis_and_audit_only(
                chapter_results_dir=results_dir,
                quality_framework_path=framework_path,
                document_name=args.name
            )

            print("\n✓ Synthesis and audit complete!")
            print(f"  Final analysis: {results['synthesis']}")
            print(f"  Audit report: {results['audit']}")

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
