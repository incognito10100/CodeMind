#!/usr/bin/env python3
"""
CodeMind CLI - Run dataset generation experiments.

Usage:
    python scripts/run_experiment.py --config experiments/configs/gpt4_python.yaml
"""

import asyncio
import click
from sympy import python
import yaml
from pathlib import Path
from loguru import logger
from datetime import datetime
from codemind.schemas.dataset import ExperimentConfig
from codemind.agents.openai_agent import OpenAIAgent
from codemind.agents.anthropic_agent import AnthropicAgent
from codemind.agents.base import ToolRegistry
from codemind.orchestration.conversation import ConversationOrchestrator
from codemind.loaders.repository import RepositoryLoader
from codemind.tasks.generator import TaskGenerator
from codemind.dataset.builder import DatasetBuilder
from codemind.agents.ollama_agent import OllamaAgent
from dotenv import load_dotenv
load_dotenv()

from codemind.tools.file_search import (
    FileSearchTool,
    FILE_SEARCH_TOOL_DEFINITION,
    READ_FILE_TOOL_DEFINITION,
    FIND_DEFINITION_TOOL_DEFINITION,
)
from codemind.schemas.dataset import (
    ExperimentConfig,
    RepositoryMetadata,
    TaskType,
)


@click.command()
@click.option(
    "--config",
    type=click.Path(exists=True),
    required=True,
    help="Path to experiment config YAML",
)
@click.option(
    "--output-dir",
    type=click.Path(),
    default="./datasets",
    help="Output directory for generated datasets",
)
@click.option(
    "--verbose",
    is_flag=True,
    help="Enable verbose logging",
)


def main(config: str, output_dir: str, verbose: bool):
    """Run CodeMind dataset generation experiment"""
    
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    logger.remove()
    logger.add(
        lambda msg: click.echo(msg, err=True),
        level=log_level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )
    
    # Load config
    with open(config, 'r') as f:
        config_dict = yaml.safe_load(f)
    
    experiment_config = ExperimentConfig(**config_dict)
    
    logger.info(f"Starting experiment: {experiment_config.experiment_id}")
    logger.info(f"Model: {experiment_config.model_provider}/{experiment_config.model_name}")
    
    # Run experiment
    asyncio.run(run_experiment(experiment_config, output_dir))


async def run_experiment(config: ExperimentConfig, output_dir: str):
    """Execute the experiment"""
    
    # Initialize agent
    if config.model_provider == "openai":
        agent = OpenAIAgent(
            model_name=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
    elif config.model_provider == "anthropic":
        agent = AnthropicAgent(
            model_name=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

    elif config.model_provider == "ollama":
        agent = OllamaAgent(
            model_name=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
    )

    else:
        raise ValueError(f"Unsupported provider: {config.model_provider}")
    
    logger.info(f"Initialized {agent.provider_name} agent")
    
    # Initialize loaders and generators
    repo_loader = RepositoryLoader()
    task_generator = TaskGenerator()
    dataset_builder = DatasetBuilder(Path(output_dir))
    
    all_samples = []
    
    # Process each repository
    for repo_url in config.repositories[:config.max_repos]:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing repository: {repo_url}")
        logger.info(f"{'='*60}\n")
        
        try:
            # Load repository
            repo_path, repo_metadata = await repo_loader.load_repository(repo_url)
            logger.info(f"Loaded repository: {repo_metadata.repo_name}")
            
        except Exception as e:
            logger.error(f"Failed to load {repo_url}: {e}")
            continue
        
        # Setup tools for this repository
        tools = setup_tools(repo_path)
        
        # Create orchestrator
        orchestrator = ConversationOrchestrator(
            agent=agent,
            tools=tools,
            max_turns=config.max_turns,
            timeout_seconds=config.timeout_seconds,
        )
        
        # Generate tasks
        tasks = task_generator.generate_tasks(
            repository=repo_metadata,
            task_types=config.task_types,
            num_tasks=config.tasks_per_repo,
            repo_path=repo_path,
        )
        
        logger.info(f"Generated {len(tasks)} tasks for {repo_metadata.repo_name}")
        
        # Run conversations
        for task_idx, task in enumerate(tasks):
            logger.info(f"\nTask {task_idx + 1}/{len(tasks)}: {task['title']}")
            
            conversation_id = f"{config.experiment_id}_{repo_metadata.repo_name}_{task_idx}"
            
            try:
                sample = await orchestrator.run_conversation(
                    conversation_id=conversation_id,
                    experiment_id=config.experiment_id,
                    task_type=task["type"],
                    issue_title=task["title"],
                    issue_description=task["description"],
                    repository=repo_metadata,
                    ground_truth_files=task.get("ground_truth_files", []),
                )
                
                all_samples.append(sample)
                
                logger.success(
                    f"✓ Completed: {sample.total_turns} turns, "
                    f"{sample.total_tokens} tokens, "
                    f"${sample.total_cost_usd:.4f}"
                )
                
            except Exception as e:
                logger.error(f"✗ Failed: {e}")
                import traceback
                traceback.print_exc()
                continue
    
    # Export complete dataset
    if all_samples:
        logger.info(f"\n{'='*60}")
        logger.info(f"Exporting dataset with {len(all_samples)} samples")
        logger.info(f"{'='*60}\n")
        
        exp_dir = dataset_builder.build_dataset(
            samples=all_samples,
            experiment_id=config.experiment_id,
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Export to requested formats
        if "jsonl" in config.export_formats:
            jsonl_path = exp_dir / f"dataset_{timestamp}.jsonl"
            dataset_builder.export_jsonl(all_samples, jsonl_path)
        
        if "parquet" in config.export_formats:
            parquet_path = exp_dir / f"dataset_{timestamp}.parquet"
            dataset_builder.export_parquet(all_samples, parquet_path)
        
        if "huggingface" in config.export_formats:
            hf_path = exp_dir / "huggingface"
            dataset_builder.export_huggingface(
                all_samples,
                config.experiment_id,
                hf_path,
            )
        
        logger.success(f"Dataset exported to {exp_dir}")
    else:
        logger.warning("No samples generated, nothing to export")


def setup_tools(repo_path: Path) -> ToolRegistry:
    """Setup tool registry with repository-specific tools"""
    
    tools = ToolRegistry()
    
    # Initialize file search tool
    file_search = FileSearchTool(repo_path)
    
    # Register tools
    tools.register(
        name="search_files",
        definition=FILE_SEARCH_TOOL_DEFINITION,
        executor=file_search.search_by_keyword,
    )
    
    tools.register(
        name="read_file",
        definition=READ_FILE_TOOL_DEFINITION,
        executor=file_search.get_file_content,
    )
    
    tools.register(
        name="find_definition",
        definition=FIND_DEFINITION_TOOL_DEFINITION,
        executor=file_search.find_definition,
    )
    
    return tools


if __name__ == "__main__":
    main()
    python
    scripts/run_experiment.py