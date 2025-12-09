# MADR Framework Examples

This directory contains example files to help you get started with the MADR Framework.

## Files

### quality_framework.md
An example quality framework document defining 11 criteria for assessing AI-generated document analyses:
- Consistency
- Coherence
- Language and Style
- Factual Accuracy
- Clarity and Relevance
- Completeness
- Traceability
- Validation
- Actionability of Recommendations
- Measurability
- Reflection and Learning

### sample_document.md
A sample IT infrastructure proposal document that demonstrates typical patterns the MADR Framework can help analyze:
- IT-centric framing that may overlook operational concerns
- Aggressive timelines that may not account for operational constraints
- Cost-benefit analyses that may not include all operational costs
- Governance structures that centralize decision-making

This document is intentionally written to highlight issues that the OT/Technical Integrity agent would identify.

## Running the Example

To run the MADR Framework on the sample document:

```bash
# From the repository root
python madr_cli.py run examples/sample_document.md \
    --framework examples/quality_framework.md \
    --name "IT Infrastructure Proposal"
```

This will:
1. Split the document into chapters
2. Analyze each chapter with the Analyzer and Critic OT agents
3. Synthesize all chapter analyses into a document-wide analysis
4. Audit the final analysis against the quality framework

Results will be saved in:
- `data/intermediate/chapters/` - Split chapters
- `data/intermediate/chapter_results/` - Per-chapter agent analyses
- `data/output/full_analysis.md` - Final synthesized analysis
- `data/output/audit_report.md` - Quality audit report

## Expected Insights

The sample document should trigger several critical observations from the OT Critic agent:

1. **Framing Issues**: The problem is framed purely from an IT efficiency perspective
2. **Domain Overreach**: IT is positioned to take control of operational technology systems
3. **Timeline Risks**: The aggressive timeline may not account for operational constraints
4. **Cost Omissions**: Operational costs of downtime and transition not included
5. **Governance Concerns**: Operational expertise excluded from decision-making
6. **Safety and Reliability**: No consideration of operational continuity requirements

The framework should provide a balanced analysis that:
- Neutrally summarizes what the document says (Analyzer)
- Critically examines it from an OT/operational perspective (Critic OT)
- Synthesizes insights across all chapters (Synthesizer)
- Validates the quality of the analysis itself (Auditor)

## Customization

You can customize this example by:

1. **Modifying the quality framework**: Add, remove, or adjust criteria
2. **Creating your own documents**: Use your own documents for analysis
3. **Adjusting agent configuration**: Enable/disable agents in `config/agents.yaml`
4. **Customizing prompts**: Modify agent prompts in `prompts/agents/`

## Notes

- The sample document is **fictional** and for demonstration purposes only
- The quality framework represents **one possible approach** - adapt it to your needs
- Results will vary based on the LLM model and provider you use
