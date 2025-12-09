# Installation Guide - MADR Framework

This guide will help you install and configure the MADR Framework.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Git (for cloning the repository)

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd MADR_Framework
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install core dependencies
pip install -r requirements.txt
```

### Optional Dependencies

Depending on your needs, you may need additional packages:

```bash
# For PDF support
pip install pypdf

# For DOCX support
pip install python-docx

# For development and testing
pip install pytest pytest-cov black flake8 mypy
```

### 4. Configure LLM Provider

Choose and configure your LLM provider:

#### Option A: Anthropic Claude

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

Make it permanent by adding to your shell profile:
```bash
# Linux/Mac - add to ~/.bashrc or ~/.zshrc
echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.bashrc

# Windows - use System Environment Variables or
setx ANTHROPIC_API_KEY "your-api-key-here"
```

#### Option B: OpenAI

```bash
export OPENAI_API_KEY="your-api-key-here"
```

#### Option C: Azure OpenAI

```bash
export AZURE_OPENAI_API_KEY="your-api-key-here"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
```

#### Option D: Local Model (Ollama)

1. Install Ollama: https://ollama.ai/
2. Pull a model: `ollama pull llama2`
3. Configure in `config/project.yaml`:
   ```yaml
   llm:
     default_provider: "local"
   ```

### 5. Verify Installation

Test that everything is working:

```bash
# Check Python version
python --version

# Check installed packages
pip list | grep -E "(anthropic|openai|pyyaml)"

# Try running the CLI
python madr_cli.py --help
```

### 6. Run Example

Test with the provided example:

```bash
python madr_cli.py run examples/sample_document.md \
    --framework examples/quality_framework.md \
    --name "Test Run"
```

If successful, you should see output in `data/output/`.

## Configuration

### Project Configuration

Edit `config/project.yaml` to configure:

- Default LLM provider and model
- Document processing settings
- Output preferences
- Logging configuration

### Agent Configuration

Edit `config/agents.yaml` to:

- Enable/disable specific agents
- Configure agent-specific LLM settings
- Adjust agent behavior

### Custom Prompts

Modify prompt files in `prompts/agents/` to customize agent behavior:

- `analyzer_agent.txt` - Content analysis behavior
- `critic_ot_agent.txt` - Critical review behavior
- `synthesizer_agent.txt` - Synthesis approach
- `auditor_agent.txt` - Audit criteria application

## Troubleshooting

### Import Errors

If you get import errors:

```bash
# Ensure you're in the repository root
pwd

# Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### API Key Issues

If you get authentication errors:

```bash
# Verify your environment variable is set
echo $ANTHROPIC_API_KEY  # or $OPENAI_API_KEY

# Check the key is valid by testing directly with the provider's API
```

### Missing Dependencies

If you get module not found errors:

```bash
# Reinstall all dependencies
pip install --force-reinstall -r requirements.txt
```

### Permission Issues

If you get permission errors:

```bash
# Ensure directories are writable
chmod -R u+w data/ logs/

# Or run with appropriate permissions
sudo python madr_cli.py ...  # Not recommended
```

## Updating

To update to the latest version:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt
```

## Uninstallation

To remove MADR Framework:

```bash
# Deactivate virtual environment if active
deactivate

# Remove the directory
cd ..
rm -rf MADR_Framework
```

## Next Steps

After installation:

1. Read the [README.md](README.md) for usage instructions
2. Check [examples/README.md](examples/README.md) for example usage
3. Review [CLAUDE.MD](CLAUDE.MD) for implementation details
4. Customize configuration for your use case

## Getting Help

If you encounter issues:

1. Check this installation guide
2. Review error messages carefully
3. Check Python and dependency versions
4. Consult the troubleshooting section
5. Open an issue on GitHub with:
   - Your Python version
   - Your operating system
   - The complete error message
   - Steps to reproduce the issue

## Development Installation

For development and contribution:

```bash
# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy

# Run tests
pytest tests/

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/
```
