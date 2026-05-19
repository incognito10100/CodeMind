"""
OpenAI agent implementation for ReasonTrace-SE.

Supports:
- GPT-4 Turbo
- GPT-4
- GPT-3.5 Turbo
- Function calling
- Reasoning trace extraction
"""

import time
from datetime import datetime
from typing import List, Dict, Any, AsyncIterator, Optional
from openai import AsyncOpenAI
from codemind.agents.base import BaseAgent
from codemind.schemas.dataset import ConversationTurn, ToolCall, ReasoningStep


class OpenAIAgent(BaseAgent):
    """OpenAI GPT agent with tool calling and reasoning extraction"""
    
    # Pricing per 1M tokens (input/output) in USD
    PRICING = {
        "gpt-4-turbo-preview": (10.0, 30.0),
        "gpt-4-turbo": (10.0, 30.0),
        "gpt-4": (30.0, 60.0),
        "gpt-3.5-turbo": (0.5, 1.5),
        "gpt-4o": (5.0, 15.0),
        "gpt-4o-mini": (0.15, 0.6),
    }
    
    def __init__(
        self,
        model_name: str = "gpt-4-turbo-preview",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        api_key: Optional[str] = None,
    ):
        super().__init__(model_name, temperature, max_tokens, api_key)
        self.client = AsyncOpenAI(api_key=api_key)
    
    async def generate_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> ConversationTurn:
        """Generate single turn with OpenAI"""
        
        start_time = time.time()
        messages = self.build_messages(conversation_history, system_prompt)
        
        # Make API call
        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        
        if available_tools:
            kwargs["tools"] = available_tools
            kwargs["tool_choice"] = "auto"
        
        response = await self.client.chat.completions.create(**kwargs)
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Extract response content
        message = response.choices[0].message
        content = message.content or ""
        
        # Extract tool calls
        tool_calls = []
        if message.tool_calls:
            for tc in message.tool_calls:
                tool_call = ToolCall(
                    timestamp=datetime.utcnow(),
                    tool_name=tc.function.name,
                    parameters=eval(tc.function.arguments),  # Parse JSON args
                    result=None,  # Will be filled by orchestrator
                    success=True,
                    latency_ms=0,  # Updated after execution
                )
                tool_calls.append(tool_call)
        
        # Extract reasoning trace
        reasoning_trace = self.extract_reasoning_trace(response)
        
        # Build ConversationTurn
        turn = ConversationTurn(
            turn_id=len(conversation_history),
            timestamp=datetime.utcnow(),
            role="assistant",
            content=content,
            tool_calls=tool_calls,
            reasoning_trace=reasoning_trace,
            retrieved_files=[],  # Filled by orchestrator
            tokens_prompt=response.usage.prompt_tokens,
            tokens_completion=response.usage.completion_tokens,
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
        
        messages = self.build_messages(conversation_history, system_prompt)
        
        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": True,
        }
        
        if available_tools:
            kwargs["tools"] = available_tools
        
        stream = await self.client.chat.completions.create(**kwargs)
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def get_cost(self, tokens_prompt: int, tokens_completion: int) -> float:
        """Calculate cost in USD"""
        if self.model_name not in self.PRICING:
            # Unknown model, estimate as GPT-4 pricing
            input_price, output_price = self.PRICING["gpt-4"]
        else:
            input_price, output_price = self.PRICING[self.model_name]
        
        cost = (
            (tokens_prompt / 1_000_000) * input_price +
            (tokens_completion / 1_000_000) * output_price
        )
        return cost
    
    def extract_reasoning_trace(self, raw_response: Any) -> List[ReasoningStep]:
        """
        Extract reasoning steps from OpenAI response.
        
        OpenAI doesn't expose internal reasoning natively, so we infer it from:
        1. Function calls (planning/action steps)
        2. Response structure (if using structured output)
        3. Custom parsing of response content
        
        For deeper reasoning extraction, we'd need to:
        - Prompt the model to output <think>...</think> tags
        - Use a reasoning-focused model (o1-preview)
        - Post-process with a judge model
        """
        
        reasoning_steps = []
        
        # If model made function calls, those are reasoning steps
        message = raw_response.choices[0].message
        if message.tool_calls:
            for idx, tc in enumerate(message.tool_calls):
                step = ReasoningStep(
                    step_id=idx,
                    timestamp=datetime.utcnow(),
                    thought=f"Need to call {tc.function.name}",
                    action=tc.function.name,
                    observation=None,  # Filled after execution
                    confidence=None,
                    tokens_used=0,  # Approximate
                    step_type="retrieval" if "search" in tc.function.name else "implementation",
                )
                reasoning_steps.append(step)
        
        # Parse content for explicit reasoning markers
        # E.g., if we prompt model to use "Thought: ... Action: ..." format
        if message.content:
            steps = self._parse_react_format(message.content)
            reasoning_steps.extend(steps)
        
        return reasoning_steps
    
    def _parse_react_format(self, content: str) -> List[ReasoningStep]:
        """
        Parse ReAct-style reasoning format:
        
        Thought: I need to find the authentication logic
        Action: search_files("authentication")
        Observation: Found 3 files
        Thought: Let me examine auth.py
        ...
        """
        steps = []
        lines = content.split("\n")
        
        current_thought = None
        current_action = None
        step_id = 0
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("Thought:"):
                current_thought = line[8:].strip()
            
            elif line.startswith("Action:"):
                current_action = line[7:].strip()
                
                if current_thought:
                    step = ReasoningStep(
                        step_id=step_id,
                        timestamp=datetime.utcnow(),
                        thought=current_thought,
                        action=current_action,
                        observation=None,
                        confidence=None,
                        tokens_used=0,
                        step_type="planning",
                    )
                    steps.append(step)
                    step_id += 1
                    current_thought = None
                    current_action = None
        
        return steps