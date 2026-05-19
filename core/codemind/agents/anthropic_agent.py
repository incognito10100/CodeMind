"""
Anthropic Claude agent implementation for ReasonTrace-SE.

Supports:
- Claude 3 Opus
- Claude 3 Sonnet
- Claude 3 Haiku
- Extended thinking mode
- Tool use
"""

import time
from datetime import datetime
from typing import List, Dict, Any, AsyncIterator, Optional
from anthropic import AsyncAnthropic
from codemind.agents.base import BaseAgent
from codemind.schemas.dataset import ConversationTurn, ToolCall, ReasoningStep


class AnthropicAgent(BaseAgent):
    """Anthropic Claude agent with extended thinking extraction"""
    
    # Pricing per 1M tokens (input/output) in USD
    PRICING = {
        "claude-3-opus-20240229": (15.0, 75.0),
        "claude-3-sonnet-20240229": (3.0, 15.0),
        "claude-3-haiku-20240307": (0.25, 1.25),
        "claude-3-5-sonnet-20241022": (3.0, 15.0),
    }
    
    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
    ):
        super().__init__(model_name, temperature, max_tokens, api_key)
        self.client = AsyncAnthropic(api_key=api_key)
    
    async def generate_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> ConversationTurn:
        """Generate single turn with Claude"""
        
        start_time = time.time()
        messages = self._build_anthropic_messages(conversation_history)
        
        # Make API call
        kwargs = {
            "model": self.model_name,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "system": system_prompt,
            "messages": messages,
        }
        
        if available_tools:
            # Convert OpenAI format to Anthropic format
            kwargs["tools"] = self._convert_tools_format(available_tools)
        
        response = await self.client.messages.create(**kwargs)
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Extract content
        content = ""
        tool_calls = []
        
        for block in response.content:
            if block.type == "text":
                content += block.text
            elif block.type == "tool_use":
                tool_call = ToolCall(
                    timestamp=datetime.utcnow(),
                    tool_name=block.name,
                    parameters=block.input,
                    result=None,
                    success=True,
                    latency_ms=0,
                )
                tool_calls.append(tool_call)
        
        # Extract reasoning trace from thinking tags
        reasoning_trace = self.extract_reasoning_trace(response)
        
        # Build ConversationTurn
        turn = ConversationTurn(
            turn_id=len(conversation_history),
            timestamp=datetime.utcnow(),
            role="assistant",
            content=content,
            tool_calls=tool_calls,
            reasoning_trace=reasoning_trace,
            retrieved_files=[],
            tokens_prompt=response.usage.input_tokens,
            tokens_completion=response.usage.output_tokens,
            latency_ms=latency_ms,
            model_name=self.model_name,
        )
        
        return turn
    
    async def stream_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AsyncIterator[str]:
        """Stream response tokens"""
        
        messages = self._build_anthropic_messages(conversation_history)
        
        kwargs = {
            "model": self.model_name,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "system": system_prompt,
            "messages": messages,
            "stream": True,
        }
        
        if available_tools:
            kwargs["tools"] = self._convert_tools_format(available_tools)
        
        async with self.client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield text
    
    def get_cost(self, tokens_prompt: int, tokens_completion: int) -> float:
        """Calculate cost in USD"""
        if self.model_name not in self.PRICING:
            # Unknown model, estimate as Opus pricing
            input_price, output_price = self.PRICING["claude-3-opus-20240229"]
        else:
            input_price, output_price = self.PRICING[self.model_name]
        
        cost = (
            (tokens_prompt / 1_000_000) * input_price +
            (tokens_completion / 1_000_000) * output_price
        )
        return cost
    
    def extract_reasoning_trace(self, raw_response: Any) -> List[ReasoningStep]:
        """
        Extract reasoning steps from Claude response.
        
        Claude can expose thinking via:
        1. <thinking>...</thinking> tags (if prompted)
        2. Tool use (actions)
        3. Structured output format
        """
        
        reasoning_steps = []
        step_id = 0
        
        # Extract from tool use
        for block in raw_response.content:
            if block.type == "tool_use":
                step = ReasoningStep(
                    step_id=step_id,
                    timestamp=datetime.utcnow(),
                    thought=f"I need to use {block.name}",
                    action=block.name,
                    observation=None,
                    confidence=None,
                    tokens_used=0,
                    step_type="retrieval" if "search" in block.name else "implementation",
                )
                reasoning_steps.append(step)
                step_id += 1
            
            elif block.type == "text":
                # Parse thinking tags if present
                thinking_steps = self._parse_thinking_tags(block.text)
                for thought in thinking_steps:
                    step = ReasoningStep(
                        step_id=step_id,
                        timestamp=datetime.utcnow(),
                        thought=thought,
                        action=None,
                        observation=None,
                        confidence=None,
                        tokens_used=len(thought.split()),  # Rough estimate
                        step_type="planning",
                    )
                    reasoning_steps.append(step)
                    step_id += 1
        
        return reasoning_steps
    
    def _parse_thinking_tags(self, text: str) -> List[str]:
        """
        Parse <thinking>...</thinking> tags from response.
        
        We prompt Claude to output:
        <thinking>
        Step 1: Analyze the problem
        Step 2: Search for relevant files
        Step 3: Implement solution
        </thinking>
        """
        thoughts = []
        
        # Simple regex-free parsing
        if "<thinking>" in text and "</thinking>" in text:
            start = text.index("<thinking>") + len("<thinking>")
            end = text.index("</thinking>")
            thinking_content = text[start:end].strip()
            
            # Split by steps
            for line in thinking_content.split("\n"):
                line = line.strip()
                if line and not line.startswith("<"):
                    thoughts.append(line)
        
        return thoughts
    
    def _build_anthropic_messages(
        self,
        conversation_history: List[ConversationTurn],
    ) -> List[Dict[str, Any]]:
        """Convert ConversationTurn to Anthropic message format"""
        messages = []
        
        for turn in conversation_history:
            if turn.role == "system":
                continue  # System prompt is separate in Anthropic
            
            # Anthropic requires strict user/assistant alternation
            if turn.role in ["user", "assistant"]:
                messages.append({
                    "role": turn.role,
                    "content": turn.content,
                })
        
        return messages
    
    def _convert_tools_format(
        self,
        openai_tools: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Convert OpenAI tool format to Anthropic format.
        
        OpenAI:
        {
            "type": "function",
            "function": {
                "name": "search",
                "description": "...",
                "parameters": {...}
            }
        }
        
        Anthropic:
        {
            "name": "search",
            "description": "...",
            "input_schema": {...}
        }
        """
        anthropic_tools = []
        
        for tool in openai_tools:
            if tool["type"] == "function":
                func = tool["function"]
                anthropic_tools.append({
                    "name": func["name"],
                    "description": func["description"],
                    "input_schema": func["parameters"],
                })
        
        return anthropic_tools