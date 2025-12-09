"""Tests for ConfigLoader."""

import pytest
from pathlib import Path
from src.utils.config_loader import ConfigLoader


class TestConfigLoader:
    """Test suite for ConfigLoader."""

    def test_load_project_config(self):
        """Test loading project configuration."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        project_config = loader.get_project_config()

        assert project_config is not None
        assert 'project' in project_config
        assert 'llm' in project_config

    def test_load_agent_config(self):
        """Test loading agent configuration."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        agent_config = loader.get_agent_config('analyzer')

        assert agent_config is not None
        assert 'name' in agent_config
        assert 'prompt_file' in agent_config

    def test_get_enabled_agents(self):
        """Test getting enabled agents."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        chapter_agents = loader.get_enabled_agents('chapter_pipeline')

        assert isinstance(chapter_agents, list)
        assert 'analyzer' in chapter_agents
        assert 'critic_ot' in chapter_agents

    def test_get_llm_config(self):
        """Test getting LLM configuration."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        llm_config = loader.get_llm_config()

        assert llm_config is not None
        assert 'default_provider' in llm_config
        assert 'providers' in llm_config

    def test_get_llm_config_with_agent_override(self):
        """Test getting LLM configuration with agent-specific overrides."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        agent_llm_config = loader.get_llm_config('analyzer')

        assert agent_llm_config is not None
        # Should merge project and agent configs

    def test_get_paths(self):
        """Test getting configured paths."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        paths = loader.get_paths()

        assert isinstance(paths, dict)
        assert 'input' in paths
        assert 'intermediate' in paths
        assert 'output' in paths
        assert all(isinstance(p, Path) for p in paths.values())

    def test_invalid_agent_name(self):
        """Test error handling for invalid agent name."""
        loader = ConfigLoader(config_dir="config")
        loader.load_all()

        with pytest.raises(ValueError):
            loader.get_agent_config('nonexistent_agent')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
