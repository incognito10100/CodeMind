"""
Conversation Orchestrator for CodeMind.

This is the core engine that:
1. Manages multi-turn conversations
2. Executes tool calls
3. Collects traces
4. Builds dataset samples
5. Handles termination conditions
"""

import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from loguru import logger

from codemind.agents.base import BaseAgent, ToolRegistry
from codemind.schemas.dataset import (
    DatasetSample,
    ConversationTurn,
    RepositoryMetadata,
    TaskType,
    FailureType,
    BehavioralMetrics,
    RetrievedFile,
    ReasoningStep,
)


class ConversationOrchestrator:
    """
    Orchestrates multi-turn agent conversations with full tracing.
    
    This is where the magic happens:
    - Agent generates response
    - Tools get executed
    - Traces get collected
    - Behavioral metrics get computed
    - Dataset sample gets compiled
    """
    
    def __init__(
        self,
        agent: BaseAgent,
        tools: ToolRegistry,
        max_turns: int = 10,
        timeout_seconds: int = 300,
    ):
        self.agent = agent
        self.tools = tools
        self.max_turns = max_turns
        self.timeout_seconds = timeout_seconds
    
    async def run_conversation(
        self,
        conversation_id: str,
        experiment_id: str,
        task_type: TaskType,
        issue_title: str,
        issue_description: str,
        repository: RepositoryMetadata,
        ground_truth_files: Optional[List[str]] = None,
        system_prompt_override: Optional[str] = None,
    ) -> DatasetSample:
        """
        Run complete multi-turn conversation and return dataset sample.
        
        This is the main entry point for dataset generation.
        """
        
        start_time = datetime.utcnow()
        logger.info(f"Starting conversation {conversation_id}")
        
        # Build system prompt with repository context
        system_prompt = system_prompt_override or self._build_system_prompt(
            repository=repository,
            task_type=task_type,
        )
        
        # Initialize conversation with user's task
        turns: List[ConversationTurn] = [
            ConversationTurn(
                turn_id=0,
                timestamp=datetime.utcnow(),
                role="user",
                content=f"# Task: {issue_title}\n\n{issue_description}",
                tool_calls=[],
                reasoning_trace=[],
                retrieved_files=[],
                tokens_prompt=0,
                tokens_completion=0,
                latency_ms=0,
                model_name=self.agent.model_name,
            )
        ]
        
        # Run conversation loop
        for turn_idx in range(1, self.max_turns + 1):
            logger.info(f"Turn {turn_idx}/{self.max_turns}")
            
            try:
                # Generate agent response
                turn = await asyncio.wait_for(
                    self.agent.generate_turn(
                        conversation_history=turns,
                        system_prompt=system_prompt,
                        available_tools=self.tools.list_tools(),
                    ),
                    timeout=self.timeout_seconds,
                )
                
                # Execute tool calls
                if turn.tool_calls:
                    logger.info(f"Executing {len(turn.tool_calls)} tool calls")
                    await self._execute_tool_calls(turn)
                    
                    # Add tool results back to conversation
                    tool_results = self._format_tool_results(turn.tool_calls)
                    if tool_results:
                        turns.append(ConversationTurn(
                            turn_id=len(turns),
                            timestamp=datetime.utcnow(),
                            role="tool",
                            content=tool_results,
                            tool_calls=[],
                            reasoning_trace=[],
                            retrieved_files=[],
                            tokens_prompt=0,
                            tokens_completion=0,
                            latency_ms=0,
                            model_name=self.agent.model_name,
                        ))
                
                turns.append(turn)
                
                # Check termination
                if self._should_terminate(turn, turns):
                    logger.info(f"Conversation terminated after {turn_idx} turns")
                    break
                    
            except asyncio.TimeoutError:
                logger.warning(f"Turn {turn_idx} timed out")
                break
            except Exception as e:
                logger.error(f"Error in turn {turn_idx}: {e}")
                break
        
        # Build final dataset sample
        duration_seconds = (datetime.utcnow() - start_time).total_seconds()
        
        sample = await self._build_dataset_sample(
            conversation_id=conversation_id,
            experiment_id=experiment_id,
            turns=turns,
            repository=repository,
            task_type=task_type,
            issue_title=issue_title,
            issue_description=issue_description,
            ground_truth_files=ground_truth_files or [],
            system_prompt=system_prompt,
            duration_seconds=duration_seconds,
        )
        
        logger.info(f"Conversation {conversation_id} completed: {len(turns)} turns, "
                   f"{sample.total_tokens} tokens, ${sample.total_cost_usd:.4f}")
        
        return sample
    
    async def _execute_tool_calls(self, turn: ConversationTurn):
        """Execute all tool calls in a turn"""
        for tool_call in turn.tool_calls:
            start_time = datetime.utcnow()
            
            try:
                result = await self.tools.execute(tool_call)
                tool_call.result = result
                tool_call.success = True
                
            except Exception as e:
                tool_call.result = f"Error: {str(e)}"
                tool_call.success = False
                tool_call.error_message = str(e)
                
            finally:
                latency = (datetime.utcnow() - start_time).total_seconds() * 1000
                tool_call.latency_ms = latency
    
    def _format_tool_results(self, tool_calls: List) -> str:
        """Format tool results for next turn"""
        results = []
        for tc in tool_calls:
            results.append(f"Tool: {tc.tool_name}\nResult: {tc.result}\n")
        return "\n".join(results)
    
    def _should_terminate(
        self,
        turn: ConversationTurn,
        all_turns: List[ConversationTurn],
    ) -> bool:
        """
        Check if conversation should terminate.
        
        Termination conditions:
        1. Agent says "DONE" or similar
        2. No tool calls and short response (agent gave up)
        3. Repeated tool calls (stuck in loop)
        4. Patch generated and validated
        """
        
        # Check for explicit completion
        completion_markers = [
            "task complete",
            "done",
            "finished",
            "solution implemented",
            "patch ready",
        ]
        
        content_lower = turn.content.lower()
        if any(marker in content_lower for marker in completion_markers):
            return True
        
        # Check for stuck behavior (same tool called 3+ times in a row)
        if len(all_turns) >= 4:
            recent_tools = []
            for t in all_turns[-4:]:
                for tc in t.tool_calls:
                    recent_tools.append(tc.tool_name)
            
            if len(recent_tools) >= 3 and len(set(recent_tools[-3:])) == 1:
                logger.warning("Agent stuck in loop, terminating")
                return True
        
        return False
    
    def _build_system_prompt(
        self,
        repository: RepositoryMetadata,
        task_type: TaskType,
    ) -> str:
        """Build system prompt with repository context"""
        
        prompt = f"""You are an expert software engineer working on a {task_type.value} task.

# Repository Context
- Repository: {repository.repo_name}
- Language: {repository.language}
- Total Files: {repository.total_files}
- Dependencies: {', '.join(repository.dependencies[:10])}

# Available Tools
You have access to tools for:
- Searching files in the repository
- Reading file contents
- Analyzing code structure
- Running tests
- Generating patches

# Instructions
1. Carefully analyze the task
2. Search for relevant files
3. Understand the codebase context
4. Implement a solution
5. Validate your solution

# Important
- Think step-by-step
- Explain your reasoning
- Use tools to gather information
- Don't hallucinate function/class names
- Verify your changes

When you're done, say "DONE" and provide your final patch.
"""
        
        return prompt
    
    async def _build_dataset_sample(
        self,
        conversation_id: str,
        experiment_id: str,
        turns: List[ConversationTurn],
        repository: RepositoryMetadata,
        task_type: TaskType,
        issue_title: str,
        issue_description: str,
        ground_truth_files: List[str],
        system_prompt: str,
        duration_seconds: float,
    ) -> DatasetSample:
        """Compile all conversation data into a dataset sample"""
        
        # Aggregate reasoning trace
        reasoning_trajectory = []
        for turn in turns:
            reasoning_trajectory.extend(turn.reasoning_trace)
        
        # Aggregate retrieved files
        all_retrieved = []
        seen_files = set()
        for turn in turns:
            for rf in turn.retrieved_files:
                if rf.file_path not in seen_files:
                    all_retrieved.append(rf)
                    seen_files.add(rf.file_path)
        
        # Tool usage summary
        tool_usage = {}
        total_tool_calls = 0
        failed_tool_calls = 0
        for turn in turns:
            for tc in turn.tool_calls:
                tool_usage[tc.tool_name] = tool_usage.get(tc.tool_name, 0) + 1
                total_tool_calls += 1
                if not tc.success:
                    failed_tool_calls += 1
        
        # Token counting
        total_tokens = sum(t.tokens_prompt + t.tokens_completion for t in turns)
        total_prompt_tokens = sum(t.tokens_prompt for t in turns)
        total_completion_tokens = sum(t.tokens_completion for t in turns)
        
        # Cost calculation
        total_cost = self.agent.get_cost(total_prompt_tokens, total_completion_tokens)
        
        # Compute behavioral metrics (placeholder - will implement full analysis later)
        behavioral_metrics = BehavioralMetrics(
            hallucination_score=0.0,  # TODO: implement hallucination detection
            hallucinated_entities=[],
            reasoning_depth=0.5,  # TODO: implement reasoning depth scoring
            reasoning_steps_count=len(reasoning_trajectory),
            context_drift=0.0,  # TODO: implement drift detection
            context_switches=0,
            consistency_score=1.0,  # TODO: implement consistency analysis
            contradictions_count=0,
            uncertainty_score=0.5,
            retrieval_precision=0.0 if not all_retrieved else 0.5,  # TODO: compute
            retrieval_recall=None,
            tool_usage_efficiency=1.0 - (failed_tool_calls / max(total_tool_calls, 1)),
            tool_calls_total=total_tool_calls,
            tool_calls_failed=failed_tool_calls,
        )
        
        # Extract patch if generated (placeholder)
        patch_generated = False
        patch_content = None
        patch_valid = False
        files_modified = []
        
        # TODO: Extract patch from conversation
        # Look for code blocks, git diffs, file edits in responses
        
        # Ground truth comparison
        correct_files = 0
        incorrect_files = 0
        missed_files = len(ground_truth_files)
        
        # TODO: Compare files_modified with ground_truth_files
        
        # Determine failure type
        failure_type = FailureType.NONE
        if not patch_generated:
            failure_type = FailureType.INCOMPLETE_SOLUTION
        
        # Build final sample
        sample = DatasetSample(
            conversation_id=conversation_id,
            experiment_id=experiment_id,
            timestamp=datetime.utcnow(),
            repository=repository,
            task_type=task_type,
            issue_title=issue_title,
            issue_description=issue_description,
            issue_url=None,
            ground_truth_files=ground_truth_files,
            ground_truth_patch=None,
            model_provider=self.agent.provider_name,
            model_name=self.agent.model_name,
            temperature=self.agent.temperature,
            max_tokens=self.agent.max_tokens,
            system_prompt=system_prompt,
            turns=turns,
            total_turns=len(turns),
            all_retrieved_files=all_retrieved,
            unique_files_retrieved=len(all_retrieved),
            reasoning_trajectory=reasoning_trajectory,
            total_reasoning_steps=len(reasoning_trajectory),
            tool_usage_summary=tool_usage,
            behavioral_metrics=behavioral_metrics,
            patch_generated=patch_generated,
            patch_content=patch_content,
            patch_valid=patch_valid,
            files_modified=files_modified,
            lines_added=0,
            lines_deleted=0,
            tests_passed=None,
            test_output=None,
            execution_error=None,
            correct_files_modified=correct_files,
            incorrect_files_modified=incorrect_files,
            missed_files=missed_files,
            failure_type=failure_type,
            failure_reason=None,
            total_tokens=total_tokens,
            total_cost_usd=total_cost,
            duration_seconds=duration_seconds,
        )
        
        return sample