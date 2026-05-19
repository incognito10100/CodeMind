"""
CodeMind - Behavioral Intelligence Framework for Software Engineering Agents

A research-grade dataset generation framework for evaluating LLM reasoning
in software engineering tasks.
"""

__version__ = "0.1.0"

from codemind.schemas.dataset import (
    DatasetSample,
    ConversationTurn,
    BehavioralMetrics,
    TaskType,
    FailureType,
    ExperimentConfig,
)

from codemind.agents.base import BaseAgent, ToolRegistry
from codemind.agents.openai_agent import OpenAIAgent
from codemind.agents.anthropic_agent import AnthropicAgent

from codemind.orchestration.conversation import ConversationOrchestrator

from codemind.loaders.repository import RepositoryLoader
from codemind.tasks.generator import TaskGenerator
from codemind.dataset.builder import DatasetBuilder

__all__ = [
    # Core schemas
    "DatasetSample",
    "ConversationTurn",
    "BehavioralMetrics",
    "TaskType",
    "FailureType",
    "ExperimentConfig",
    
    # Agents
    "BaseAgent",
    "OpenAIAgent",
    "AnthropicAgent",
    "ToolRegistry",
    
    # Orchestration
    "ConversationOrchestrator",
    
    # Infrastructure
    "RepositoryLoader",
    "TaskGenerator",
    "DatasetBuilder",
]