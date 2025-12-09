"""Configuration loader for MADR Framework."""

import os
from pathlib import Path
from typing import Dict, Any
import yaml


class ConfigLoader:
    """Loads and manages MADR Framework configuration."""

    def __init__(self, config_dir: str = "config"):
        """
        Initialize configuration loader.

        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = Path(config_dir)
        self.project_config: Dict[str, Any] = {}
        self.agent_config: Dict[str, Any] = {}

    def load_all(self) -> None:
        """Load all configuration files."""
        self.project_config = self.load_yaml(self.config_dir / "project.yaml")
        self.agent_config = self.load_yaml(self.config_dir / "agents.yaml")

    def load_yaml(self, filepath: Path) -> Dict[str, Any]:
        """
        Load a YAML configuration file.

        Args:
            filepath: Path to YAML file

        Returns:
            Parsed configuration dictionary
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML file {filepath}: {e}")

    def get_project_config(self) -> Dict[str, Any]:
        """Get project configuration."""
        return self.project_config

    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific agent.

        Args:
            agent_name: Name of the agent

        Returns:
            Agent configuration dictionary
        """
        agents = self.agent_config.get('agents', {})
        if agent_name not in agents:
            raise ValueError(f"Agent '{agent_name}' not found in configuration")
        return agents[agent_name]

    def get_enabled_agents(self, pipeline_type: str = "chapter_pipeline") -> list:
        """
        Get list of enabled agents for a pipeline.

        Args:
            pipeline_type: Type of pipeline (chapter_pipeline or document_pipeline)

        Returns:
            List of enabled agent names
        """
        execution = self.agent_config.get('execution', {})
        agents = execution.get(pipeline_type, [])

        # Filter out disabled agents
        enabled = []
        all_agents = self.agent_config.get('agents', {})
        for agent_name in agents:
            if agent_name in all_agents and all_agents[agent_name].get('enabled', True):
                enabled.append(agent_name)

        return enabled

    def get_llm_config(self, agent_name: str = None) -> Dict[str, Any]:
        """
        Get LLM configuration, optionally for a specific agent.

        Args:
            agent_name: Optional agent name for agent-specific LLM config

        Returns:
            LLM configuration dictionary
        """
        # Start with project-level LLM config
        llm_config = self.project_config.get('llm', {}).copy()

        # Override with agent-specific config if provided
        if agent_name:
            agent_cfg = self.get_agent_config(agent_name)
            agent_llm = agent_cfg.get('llm', {})

            # Merge, with agent config taking precedence
            for key, value in agent_llm.items():
                if value is not None:  # Only override if explicitly set
                    llm_config[key] = value

        return llm_config

    def get_paths(self) -> Dict[str, Path]:
        """
        Get all configured paths as Path objects.

        Returns:
            Dictionary of path names to Path objects
        """
        paths_config = self.project_config.get('paths', {})
        return {
            name: Path(path)
            for name, path in paths_config.items()
        }

    def ensure_paths_exist(self) -> None:
        """Create all configured directories if they don't exist."""
        paths = self.get_paths()
        for path in paths.values():
            path.mkdir(parents=True, exist_ok=True)

        # Also ensure chapter and result subdirectories exist
        intermediate = paths.get('intermediate', Path('data/intermediate'))
        (intermediate / 'chapters').mkdir(parents=True, exist_ok=True)
        (intermediate / 'chapter_results').mkdir(parents=True, exist_ok=True)
