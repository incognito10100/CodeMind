"""
Base agent interface for ReasonTrace-SE.

All LLM providers (OpenAI, Anthropic, local models) implement this interface.
This ensures provider-agnostic orchestration.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, AsyncIterator, Optional
from codemind.schemas.dataset import ConversationTurn, ToolCall


class BaseAgent(ABC):
    """
    Abstract base class for all LLM agents.
    
    Design principles:
    - Provider-agnostic: swap OpenAI for Anthropic with one config change
    - Traceable: all calls return structured ConversationTurn objects
    - Tool-aware: agents can call tools during reasoning
    - Cost-tracked: every call tracks tokens and cost
    """
    
    def __init__(
        self,
        model_name: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.api_key = api_key
    
    @abstractmethod
    async def generate_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> ConversationTurn:
        """
        Generate a single conversation turn.
        
        Args:
            conversation_history: Previous turns in the conversation
            system_prompt: System instructions with repository context
            available_tools: Tool definitions (OpenAI function calling format)
        
        Returns:
            ConversationTurn with reasoning trace, tool calls, and response
        """
        pass
    
    @abstractmethod
    async def stream_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AsyncIterator[str]:
        """
        Stream response tokens as they're generated.
        
        Useful for:
        - Real-time UI updates
        - Early termination
        - Progressive reasoning visualization
        """
        pass
    
    @abstractmethod
    def get_cost(self, tokens_prompt: int, tokens_completion: int) -> float:
        """
        Calculate cost in USD for a completion.
        
        Each provider has different pricing:
        - GPT-4 Turbo: $10/$30 per 1M tokens
        - Claude Opus: $15/$75 per 1M tokens
        - Local models: $0
        """
        pass
    
    @abstractmethod
    def extract_reasoning_trace(self, raw_response: Any) -> List[Dict[str, Any]]:
        """
        Extract reasoning steps from model response.
        
        Different models expose reasoning differently:
        - OpenAI: via function calls or structured output
        - Anthropic: via thinking tags
        - Local: may need custom parsing
        """
        pass
    
    def build_messages(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
    ) -> List[Dict[str, str]]:
        """
        Convert ConversationTurn objects to provider-specific message format.
        
        Most providers use similar formats:
        [
            {"role": "system", "content": "..."},
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."},
        ]
        """
        messages = [{"role": "system", "content": system_prompt}]
        
        for turn in conversation_history:
            if turn.role == "system":
                continue  # Already added
            
            messages.append({
                "role": turn.role,
                "content": turn.content,
            })
        
        return messages
    
    @property
    def provider_name(self) -> str:
        """Return provider name (openai, anthropic, etc.)"""
        return self.__class__.__name__.lower().replace("agent", "")


class ToolRegistry:
    """
    Registry of available tools for agents.
    
    Tools are defined in OpenAI function calling format:
    {
        "name": "file_search",
        "description": "Search for relevant files in the repository",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "top_k": {"type": "integer"}
            }
        }
    }
    """
    
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._executors: Dict[str, Any] = {}
    
    def register(
        self,
        name: str,
        definition: Dict[str, Any],
        executor: Any,
    ):
        """Register a tool with its definition and executor function"""
        self._tools[name] = definition
        self._executors[name] = executor
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """Return all tool definitions"""
        return list(self._tools.values())
    
    async def execute(
        self,
        tool_call: ToolCall,
    ) -> str:
        """Execute a tool call and return result"""
        if tool_call.tool_name not in self._executors:
            return f"Error: Tool {tool_call.tool_name} not found"
        
        executor = self._executors[tool_call.tool_name]
        
        try:
            result = await executor(**tool_call.parameters)
            return str(result)
        except Exception as e:
            return f"Error executing {tool_call.tool_name}: {str(e)}"
    
    def get_tool(self, name: str) -> Optional[Dict[str, Any]]:
        """Get tool definition by name"""
        return self._tools.get(name)