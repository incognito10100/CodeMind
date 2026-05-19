"""
Core dataset schemas for ReasonTrace-SE.

This module defines the complete data structure for behavioral intelligence datasets.
Every conversation, trace, and metric flows through these schemas.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime
from enum import Enum


class TaskType(str, Enum):
    """Types of software engineering tasks"""
    BUG_FIX = "bug_fix"
    FEATURE_REQUEST = "feature_request"
    REFACTORING = "refactoring"
    DEBUGGING = "debugging"
    ARCHITECTURE = "architecture"
    TEST_GENERATION = "test_generation"
    CODE_REVIEW = "code_review"


class FailureType(str, Enum):
    """Categories of agent failures"""
    HALLUCINATION = "hallucination"
    CONTEXT_DRIFT = "context_drift"
    REASONING_COLLAPSE = "reasoning_collapse"
    INCORRECT_LOGIC = "incorrect_logic"
    INCOMPLETE_SOLUTION = "incomplete_solution"
    TIMEOUT = "timeout"
    NONE = "none"


class ToolCall(BaseModel):
    """Single tool invocation during conversation"""
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "timestamp": "2024-01-15T10:30:00",
            "tool_name": "file_search",
            "parameters": {"query": "authentication logic", "top_k": 5},
            "result": "Found 5 relevant files",
            "success": True,
            "latency_ms": 234.5
        }
    })
    
    timestamp: datetime
    tool_name: str
    parameters: Dict[str, Any]
    result: Optional[str] = None
    success: bool
    latency_ms: float
    error_message: Optional[str] = None


class RetrievedFile(BaseModel):
    """File retrieved during conversation"""
    file_path: str
    retrieval_method: Literal["vector_search", "graph_traversal", "explicit_request", "dependency"]
    relevance_score: float = Field(ge=0.0, le=1.0)
    used_in_solution: bool
    chunk_indices: Optional[List[int]] = None
    retrieval_timestamp: datetime


class ReasoningStep(BaseModel):
    """Single step in reasoning trace (inspired by ReAct pattern)"""
    step_id: int
    timestamp: datetime
    thought: str  # Agent's internal reasoning
    action: Optional[str] = None  # Action taken (tool call, file edit, etc.)
    observation: Optional[str] = None  # Result of action
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    tokens_used: int
    step_type: Literal["planning", "retrieval", "analysis", "implementation", "verification"]


class ConversationTurn(BaseModel):
    """Single turn in multi-turn conversation"""
    turn_id: int
    timestamp: datetime
    role: Literal["user", "assistant", "system", "tool"]
    content: str
    tool_calls: List[ToolCall] = []
    reasoning_trace: List[ReasoningStep] = []
    retrieved_files: List[RetrievedFile] = []
    tokens_prompt: int
    tokens_completion: int
    latency_ms: float
    model_name: str


class BehavioralMetrics(BaseModel):
    """
    Behavioral intelligence metrics.
    
    These metrics capture HOW the agent thinks, not just whether it succeeds.
    Core research contribution of ReasonTrace-SE.
    """
    
    # Hallucination Analysis
    hallucination_score: float = Field(
        ge=0.0, le=1.0,
        description="0=no hallucination, 1=severe hallucinated APIs/functions"
    )
    hallucinated_entities: List[str] = Field(
        default=[],
        description="List of hallucinated function/class/variable names"
    )
    
    # Reasoning Quality
    reasoning_depth: float = Field(
        ge=0.0, le=1.0,
        description="0=shallow/no reasoning, 1=deep multi-step reasoning"
    )
    reasoning_steps_count: int
    
    # Context Management
    context_drift: float = Field(
        ge=0.0, le=1.0,
        description="0=no drift, 1=severe drift from original task"
    )
    context_switches: int = Field(
        description="Number of times agent switched focus between files/concepts"
    )
    
    # Consistency
    consistency_score: float = Field(
        ge=0.0, le=1.0,
        description="0=contradicts itself, 1=fully consistent"
    )
    contradictions_count: int
    
    # Uncertainty
    uncertainty_score: float = Field(
        ge=0.0, le=1.0,
        description="0=overconfident, 1=appropriately uncertain"
    )
    
    # Retrieval Quality
    retrieval_precision: float = Field(
        ge=0.0, le=1.0,
        description="Fraction of retrieved files actually used"
    )
    retrieval_recall: Optional[float] = Field(
        None, ge=0.0, le=1.0,
        description="Fraction of ground truth files retrieved (if known)"
    )
    
    # Tool Usage
    tool_usage_efficiency: float = Field(
        ge=0.0, le=1.0,
        description="0=wasted tool calls, 1=efficient tool usage"
    )
    tool_calls_total: int
    tool_calls_failed: int


class RepositoryMetadata(BaseModel):
    """Repository context information"""
    repo_url: str
    repo_name: str
    repo_owner: str
    commit_sha: str
    branch: str = "main"
    
    # Repository stats
    stars: int
    forks: int
    language: str
    total_files: int
    total_lines: int
    
    # Parsed metadata
    dependencies: List[str] = []
    entry_points: List[str] = []
    test_files: List[str] = []


class DatasetSample(BaseModel):
    """
    Complete dataset sample - the core artifact.
    
    This is what gets exported to HuggingFace, analyzed in papers,
    and used for benchmarking.
    """
    model_config = ConfigDict(protected_namespaces=())
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "conversation_id": "conv_20240115_103045_abc123",
            "experiment_id": "exp_gpt4_python_repos_v1",
            "task_type": "bug_fix",
            "model_name": "gpt-4-turbo-preview"
        }
    })
    
    # ============ Identifiers ============
    conversation_id: str = Field(description="Unique conversation identifier")
    experiment_id: str = Field(description="Experiment batch identifier")
    timestamp: datetime
    
    # ============ Repository Context ============
    repository: RepositoryMetadata
    
    # ============ Task Definition ============
    task_type: TaskType
    issue_title: str
    issue_description: str
    issue_url: Optional[str] = None
    ground_truth_files: List[str] = Field(
        default=[],
        description="Files that SHOULD be modified (for evaluation)"
    )
    ground_truth_patch: Optional[str] = None
    
    # ============ Model Configuration ============
    model_provider: Literal["openai", "anthropic", "local", "vllm", "ollama"]
    model_name: str
    temperature: float
    max_tokens: int
    system_prompt: str
    
    # ============ Conversation Trace ============
    turns: List[ConversationTurn]
    total_turns: int
    
    # ============ Aggregated Retrieval ============
    all_retrieved_files: List[RetrievedFile] = Field(
        description="All files retrieved across all turns"
    )
    unique_files_retrieved: int
    
    # ============ Aggregated Reasoning ============
    reasoning_trajectory: List[ReasoningStep] = Field(
        description="Complete reasoning trace across all turns"
    )
    total_reasoning_steps: int
    
    # ============ Tool Usage Summary ============
    tool_usage_summary: Dict[str, int] = Field(
        description="tool_name -> count mapping"
    )
    
    # ============ Behavioral Analysis ============
    behavioral_metrics: BehavioralMetrics
    
    # ============ Solution Artifacts ============
    patch_generated: bool
    patch_content: Optional[str] = None
    patch_valid: bool = Field(
        description="Whether patch is syntactically valid"
    )
    files_modified: List[str] = []
    lines_added: int = 0
    lines_deleted: int = 0
    
    # ============ Execution Results ============
    tests_passed: Optional[bool] = None
    test_output: Optional[str] = None
    execution_error: Optional[str] = None
    
    # ============ Ground Truth Comparison ============
    correct_files_modified: int = Field(
        description="Number of correct files in the patch"
    )
    incorrect_files_modified: int = Field(
        description="Number of incorrect files modified"
    )
    missed_files: int = Field(
        description="Number of ground truth files not modified"
    )
    
    # ============ Failure Analysis ============
    failure_type: FailureType
    failure_reason: Optional[str] = None
    
    # ============ Cost & Performance ============
    total_tokens: int
    total_cost_usd: float
    duration_seconds: float
    
    # ============ Metadata ============
    dataset_version: str = "0.1.0"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ExperimentConfig(BaseModel):
    """Configuration for a dataset generation experiment"""
    experiment_id: str
    description: str
    
    # Repository selection
    repositories: List[str]  # URLs or paths
    max_repos: int = 10
    
    # Task generation
    tasks_per_repo: int = 10
    task_types: List[TaskType]
    
    # Model configuration
    model_provider: Literal["openai", "anthropic", "local", "vllm", "ollama"]
    model_name: str
    temperature: float = 0.7
    max_tokens: int = 4096
    
    # Conversation settings
    max_turns: int = 10
    timeout_seconds: int = 300
    
    # Output settings
    output_dir: str = "./datasets"
    export_formats: List[Literal["jsonl", "parquet", "huggingface"]] = ["jsonl", "parquet"]