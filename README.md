# MADR Framework

**Multi-Agent Document Review & Audit Framework**

A systematic framework for analyzing large documents using multiple specialized AI agents, with a focus on quality assurance and critical review.

## Overview

MADR Framework provides a structured approach to document analysis by:

1. **Splitting** large documents into manageable chapters
2. **Analyzing** each chapter with multiple specialized agents
3. **Synthesizing** chapter analyses into a coherent document-wide analysis
4. **Auditing** the final analysis against a quality framework

### Key Features

- 🤖 **Multi-Agent Architecture**: Specialized agents for different perspectives (content analysis, technical critique, synthesis, auditing)
- 🔧 **Configurable**: Agents, prompts, and quality criteria defined in configuration files
- 🔌 **LLM Provider Agnostic**: Supports Anthropic, OpenAI, Azure OpenAI, and local models
- 📝 **Multiple Format Support**: Processes Markdown, plain text, PDF, and DOCX files
- 🎯 **Quality Assurance**: Built-in auditing against customizable quality frameworks
- 📊 **Transparent**: All intermediate results saved as artifacts for review and traceability

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd MADR_Framework

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. **Set up your LLM provider**:
   ```bash
   # For Anthropic Claude
   export ANTHROPIC_API_KEY="your-api-key"

   # For OpenAI
   export OPENAI_API_KEY="your-api-key"
   ```

2. **Configure agents** (optional):
   Edit `config/project.yaml` and `config/agents.yaml` to customize behavior.

### Basic Usage

```bash
# Run the complete pipeline
python madr_cli.py run path/to/document.md --framework path/to/quality_framework.md

# Run only chapter analysis
python madr_cli.py analyze path/to/document.md

# Run only synthesis and audit (after analysis)
python madr_cli.py synthesize --name "My Document"
```

## Architecture

### Workflow

```
┌─────────────────┐
│  Load Document  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Split Chapters  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│   Multi-Agent Chapter Review    │
│  ┌──────────┐  ┌─────────────┐ │
│  │ Analyzer │  │  Critic OT  │ │
│  └──────────┘  └─────────────┘ │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────┐
│   Synthesize    │
│ (Document-wide) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│      Audit      │
│ (vs. Quality    │
│   Framework)    │
└─────────────────┘
```

### Agents

#### 1. Analyzer Agent
- **Purpose**: Neutral, structured content analysis
- **Outputs**: Summary, key claims, assumptions, dependencies, open questions

#### 2. Custodian of Technical Integrity (Critic OT)
- **Purpose**: Critical analysis from OT/Technical/Asset Management perspective
- **Detects**: Logical fallacies, framing issues, domain conflicts, OT-specific risks
- **Outputs**: Critical analysis, counter-arguments, alternative formulations

#### 3. Synthesizer Agent
- **Purpose**: Combine all chapter analyses into coherent document-wide analysis
- **Outputs**: Executive summary, cross-chapter themes, structural weaknesses, global recommendations

#### 4. Auditor Agent
- **Purpose**: Audit AI-generated analysis against quality framework
- **Outputs**: Criteria scores, detailed assessment, improvement recommendations

## Configuration

### Project Configuration (`config/project.yaml`)

Configure:
- LLM provider settings
- Document processing options
- Output preferences
- Logging

### Agent Configuration (`config/agents.yaml`)

Configure:
- Which agents to use
- Agent-specific LLM settings
- Output formats
- Execution order

### Agent Prompts (`prompts/agents/`)

Each agent has a dedicated prompt file defining its role, responsibilities, and output format.

## Directory Structure

```
MADR_Framework/
├── config/                 # Configuration files
│   ├── project.yaml        # Project-wide settings
│   └── agents.yaml         # Agent configuration
├── prompts/                # Agent prompts
│   ├── agents/             # Individual agent prompts
│   └── templates/          # Output templates
├── data/
│   ├── input/              # Source documents and quality framework
│   ├── intermediate/       # Split chapters and chapter results
│   │   ├── chapters/
│   │   └── chapter_results/
│   └── output/             # Final analysis and audit report
├── src/                    # Source code
│   ├── agents/             # Agent implementations
│   ├── pipeline/           # Pipeline orchestration
│   └── utils/              # Utilities (config, LLM client, document loader)
├── tests/                  # Tests
├── madr_cli.py             # Command-line interface
└── requirements.txt        # Python dependencies
```

## Quality Framework

The quality framework defines criteria for auditing the AI-generated analysis. Standard criteria include:

- **Consistency**: Terminology, logic, narrative coherence
- **Coherence**: Structure, connections, conclusions
- **Language & Style**: Clarity, professionalism, accessibility
- **Factual Accuracy**: Correct terminology and references
- **Clarity & Relevance**: Focus and conciseness
- **Completeness**: Coverage and depth
- **Traceability**: Evidence and reasoning transparency
- **Validation**: Credibility and verification
- **Actionability**: Concrete, feasible recommendations
- **Measurability**: Defined success criteria
- **Reflection**: Broader insights and learning

**Important**: The quality framework is applied to the **AI-generated analysis**, not the source document.

## Use Cases

### 1. IT/OT Document Review
Review IT architecture documents from an OT/Technical perspective to ensure operational concerns are addressed.

### 2. Policy Document Analysis
Systematically analyze policy documents to identify gaps, inconsistencies, and areas for improvement.

### 3. Quality Assurance
Audit internal reports and recommendations before submission to stakeholders.

### 4. Governance & Compliance
Ensure documents meet quality standards and regulatory requirements.

## Development

### Running Tests

```bash
pytest tests/
```

### Adding Custom Agents

1. Create prompt file in `prompts/agents/`
2. Add agent configuration to `config/agents.yaml`
3. Implement agent class in `src/agents/` (inherit from `BaseAgent`)
4. Register agent in pipeline configuration

## Documentation

- See `CLAUDE.MD` for detailed implementation guidance
- See `project_definition.txt` for complete project specification
- See individual prompt files for agent-specific documentation

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Support

For issues and questions, please open an issue on GitHub.

---

**MADR Framework** - Systematic document analysis through multi-agent collaboration.
