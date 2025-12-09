# CLAUDE.MD - Multi-Agent Document Review & Audit Framework

## Project Overview

This is a **Multi-Agent Document Review & Audit Framework (MADR)** designed to systematically analyze, critically assess, and audit large documents using a multi-agent approach.

**Source Language**: Dutch (project_definition.txt)
**Purpose**: Provide a reusable framework for document analysis, particularly for policy documents, architecture documents, PSAs, SLAs, and quality frameworks.

## Core Concept

The framework operates in a systematic pipeline:

1. **Split**: Large source documents are split by chapter
2. **Multi-Agent Review**: Each chapter is reviewed by multiple specialized agents, each with their own perspective
3. **Chapter Artifacts**: Results per chapter are stored as separate artifacts
4. **Synthesis**: All chapter results are merged into one coherent document-wide analysis
5. **Audit**: The final analysis is tested against a separate quality framework document

## Multi-Agent Architecture

### Agent Types

The framework uses specialized agents, each with their own role, perspective, and system prompt:

#### 1. Analyzer Agent
- **Purpose**: Neutral, structured content analysis per chapter
- **Outputs**:
  - Summary
  - Key claims and assumptions
  - Dependencies and context
  - Open questions and ambiguities

#### 2. Critical Agent / OT-Custodian ("Custodian of Technical Integrity")
- **Purpose**: Protect OT/Technical/Asset Management interests
- **Detects**:
  - Logical fallacies, framing, and scope abuse
  - Risks to asset continuity, OT security, and asset management
  - IT-centric dominance or domain overreach
- **Outputs**:
  - Alternative formulations
  - Counter-arguments from OT/Asset Management perspective

#### 3. Language & Style Agent (Optional)
- **Purpose**: Focus on readability, tone, accessibility, and consistent language use

#### 4. Synthesizer Agent
- **Purpose**: Combines all chapter results from multiple agents
- **Outputs**:
  - One consistent, document-wide overview
  - Cross-chapter themes (structural weaknesses, repeating patterns)
  - Global recommendations

#### 5. Auditor Agent
- **Purpose**: Tests the final analysis against the quality framework
- **Outputs**:
  - Checklist per criterion (fully met / partially met / not met / not applicable)
  - Structured audit report with improvement recommendations

### Design Principle: Extensibility

The framework **defines the agent architecture** but **doesn't limit** implementation to one specific agent profile. New agents can be easily added by:
- Creating new system prompts
- Updating configuration files
- No code changes required

## Quality Framework Criteria

The project uses a **quality framework document** as the central reference for assessment.

### Scope of the Quality Framework

**Critical Distinction**: The quality framework is **exclusively applied to the final analysis** (the merged, document-wide output from the framework). The framework is **NOT** applied to:

* The **original source document** being analyzed
* The **individual chapter results** from separate agents

The intermediate products (per-chapter analyses and assessments) serve as input for the synthesis step but are not individually tested against the quality framework. Only the **final, merged analysis** is made auditable via the quality criteria.

This distinction prevents the framework from inadvertently attempting to assess the source document itself. The framework generates an AI-driven analysis of the source document, and **that analysis** is then tested against the quality framework to ensure the quality of the AI-generated output.

### Quality Criteria

Main criteria include:

- **Consistency**: Terminology, definitions, coherence between problem-analysis-conclusions
- **Coherence**: Logical structure, conclusions align with analysis
- **Language and Style**: Clear, neutral, professional, technical terms explained
- **Factual Accuracy**: Correct terms, data, references
- **Clarity and Relevance**: Accessible, no redundancy or duplicates
- **Completeness**: All necessary components present (document-type dependent)
- **Traceability**: Conclusions traceable to source data/analyses
- **Validation/Testing**: Recognition by experts or data where relevant
- **Goal-Oriented Recommendations**: Directly linked to causes or findings
- **Measurability of Effect**: How measure effectiveness is monitored
- **Reflection and Lessons Learned**: Broader insights, process or system learnings

The quality framework is **configurable** and can be replaced or extended per project.

## Workflow Pipeline

### 1. Load & Split
- **Module**: `document_loader` + `splitter`
- **Input**: Source document
- **Output**: `chapter_01.md`, `chapter_02.md`, etc. in `data/intermediate/chapters/`

### 2. Chapter Pipeline (Multi-Agent)
- **Module**: `chapter_pipeline`
- **Process**: For each chapter:
  - Run Analyzer Agent → content analysis
  - Run Critical Agent(s) → critical assessment, OT/Technical interests
  - (Optional) Run Language & Style Agent, other domain-specific agents
- **Output per chapter**:
  - `chapter_01.analyzer.md`
  - `chapter_01.critic_ot.md`
  - `chapter_01.style.md`
  - etc.

### 3. Synthesis
- **Module**: `merger` / `synthesizer`
- **Process**: Bundles per-chapter results
- **Output**: `data/output/full_analysis.md` (document-wide analysis & critical argumentation)

### 4. Audit
- **Module**: `auditor`
- **Input**:
  - `full_analysis.md` (the AI-generated final analysis)
  - `audit_criteria.*` (quality framework)
- **Process**: Auditor Agent tests the **final analysis** (not the source document!) per criterion from the quality framework to assess the quality of the AI-generated analysis
- **Output**: `data/output/audit_report.md` (table format + explanation)

**Important**: The audit exclusively tests the AI-generated final analysis against the quality framework. The original source document and individual chapter results are not tested against this framework.

### 5. CLI / Orchestration
- Single command-line entry point that can:
  - Run the complete pipeline
  - Run specific steps (e.g., only chapter analysis or only audit)

## Repository Structure (Conceptual)

```
MADR_Framework/
├── config/           # Project and agent configuration (YAML)
├── prompts/          # System prompts per agent (including default "Custodian of Technical Integrity")
├── data/
│   ├── input/        # Source document + quality framework
│   ├── intermediate/ # Split chapters + per-chapter results
│   └── output/       # Final analysis and audit report
├── src/              # Implementation: loader, splitter, agents, pipelines, auditor
└── tests/            # Basic tests for pipeline and modules
```

**Architecture Principle**: Clear separation between **configuration**, **prompts**, **data**, and **code**.

## Functional Scope

### In Scope (v1)

1. **Document Input & Pre-processing**
   - Support for: Markdown, text, preferably PDF/DOCX (via converter)
   - Split source document into chapters based on headings, table of contents, or LLM-based segmentation

2. **Chapter-wise Multi-Agent Review**
   - Per chapter: call one or multiple agents
   - Generate separate result per agent (Markdown/JSON)
   - Store all intermediate results in structured folder hierarchy

3. **Document-wide Synthesis**
   - Collect all chapter results
   - Synthesizer Agent produces coherent total overview and global argumentation
   - Explicit attention to consistency in terms, definitions, and conclusion lines

4. **Audit Against Quality Framework**
   - Read audit/quality framework as reference
   - Auditor Agent assesses the **AI-generated final analysis** (not the source document!) per criterion
   - Quality framework ensures the quality and reliability of the AI-generated output
   - Generate audit report with scores/status, justification, concrete improvement recommendations

5. **Artifact Management**
   - All steps produce explicit artifacts
   - Artifacts suitable for version control (Git), review, and reuse

### Out of Scope (v1)

- Full web UI or workflow management
- Complex rights and authorization layer
- Automated integration with external systems (SharePoint, Confluence, etc.)

## Non-Functional Requirements

- **Transparency & Traceability**: Every LLM call produces a traceable result stored in a file, linkable to chapter/agent
- **Configuration-Driven**: Agents, models, prompts, and quality frameworks set via configuration files (e.g., YAML). No hard-coded model/provider coupling
- **Reusability**: Framework reusable for different documents, domains, and organizations by only changing:
  - Prompts
  - Quality framework
  - Agent configuration
- **Extensibility**: New agents, extra audit criteria, or additional processing steps can be added without breaking existing architecture
- **Reproducibility**: A complete run (with config, prompts, and input documents) can be re-executed later with comparable results

## Use Cases

1. **Review ICT/Architecture Documents from OT/Technical Perspective**
   - Input: PSA, "basic ICT frameworks," or other IT document
   - Activate "Custodian of Technical Integrity" as critical agent
   - Result: Document-wide analysis + audit report ready for IT feedback

2. **Quality Control of Internal Reports/Advice**
   - Use quality framework as generic assessment framework
   - Improve own documents before sending to management or external parties

3. **Training & Governance**
   - Repo serves as reference implementation for data-driven quality control of documentation and decision-making

## Implementation Guidelines for Claude

### When Working on This Project:

1. **Configuration-First Approach**
   - Always check `config/` directory for existing configurations
   - New agents should be added via configuration, not hardcoded
   - Use YAML for all configuration files

2. **Prompt Management**
   - Store all system prompts in `prompts/` directory
   - Use descriptive filenames: `analyzer_agent.txt`, `ot_custodian.txt`, etc.
   - Keep prompts versioned and traceable

3. **Data Flow**
   - Always preserve intermediate artifacts
   - Use consistent naming: `chapter_XX.{agent_name}.md`
   - Maintain clear separation between input, intermediate, and output data

4. **Agent Development**
   - Each agent should have a clear, single responsibility
   - Document agent purpose, inputs, and outputs
   - Make agents reusable across different document types

5. **Testing**
   - Test each pipeline stage independently
   - Create test documents in multiple formats
   - Verify artifact generation at each step

6. **Extensions**
   - New agents should follow existing patterns
   - Document new quality criteria in the framework
   - Maintain backward compatibility with existing configurations

### Key Technical Considerations:

- **LLM Provider Agnostic**: Framework should support multiple LLM providers (OpenAI, Anthropic, local models)
- **Token Management**: Large documents require careful chunking and token management
- **Error Handling**: Pipeline should be resumable if a step fails
- **Versioning**: Track which model/prompt version was used for each artifact

### Critical Architecture Principle: Quality Framework Scope

**Always remember**: The quality framework is applied ONLY to the final, AI-generated analysis output, NOT to:
- The original source document being analyzed
- Individual chapter results from agents

This architectural principle must be maintained throughout the implementation:
- Chapter agents analyze and critique the source document content
- The Synthesizer Agent merges chapter results into a coherent final analysis
- The Auditor Agent validates the quality of THIS final analysis against the framework
- The audit ensures the AI output meets quality standards, not that the source document does

## Current Status

This project is in the **definition/design phase**. The project_definition.txt serves as the foundational specification for implementation.

## Next Steps for Implementation

1. Set up repository structure (config/, prompts/, data/, src/, tests/)
2. Define configuration schema (YAML)
3. Implement document loader and splitter
4. Create first agent implementation (Analyzer)
5. Develop chapter pipeline orchestration
6. Implement synthesis module
7. Develop auditor module
8. Create CLI interface
9. Add comprehensive tests
10. Document usage and examples
