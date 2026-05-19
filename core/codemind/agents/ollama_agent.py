"""
Ollama local model agent for CodeMind
"""

import time
import requests
from datetime import datetime
from typing import List, Dict, Any, AsyncIterator, Optional

from codemind.agents.base import BaseAgent
from codemind.schemas.dataset import ConversationTurn, ToolCall, ReasoningStep


class OllamaAgent(BaseAgent):
    """Local Ollama agent - 100% free!"""
    
    def __init__(
        self,
        model_name: str = "qwen2.5-coder",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        base_url: str = "http://localhost:11434",
    ):
        super().__init__(model_name, temperature, max_tokens, None)
        self.base_url = base_url
    
    async def generate_turn(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
        available_tools: Optional[List[Dict[str, Any]]] = None,
    ) -> ConversationTurn:
        """Generate single turn with Ollama"""
        
        start_time = time.time()
        
        # Build prompt
        prompt = self._build_prompt(conversation_history, system_prompt)
        
        # Call Ollama API
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                }
            }
        )
        
        result = response.json()
        content = result.get("response", "")
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Estimate tokens (rough)
        tokens_prompt = len(prompt.split())
        tokens_completion = len(content.split())
        
        # Build turn
        turn = ConversationTurn(
            turn_id=len(conversation_history),
            timestamp=datetime.utcnow(),
            role="assistant",
            content=content,
            tool_calls=[],  # TODO: add tool support
            reasoning_trace=[],
            retrieved_files=[],
            tokens_prompt=tokens_prompt,
            tokens_completion=tokens_completion,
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
        """Stream not implemented yet"""
        turn = await self.generate_turn(conversation_history, system_prompt, available_tools)
        yield turn.content
    
    def get_cost(self, tokens_prompt: int, tokens_completion: int) -> float:
        """Local models are FREE!"""
        return 0.0
    
    def extract_reasoning_trace(self, raw_response: Any) -> List[ReasoningStep]:
        """Extract reasoning from response"""
        return []  # Simple implementation
    
    def _build_prompt(
        self,
        conversation_history: List[ConversationTurn],
        system_prompt: str,
    ) -> str:
        """Build prompt from conversation"""
        
        prompt = f"{system_prompt}\n\n"
        
        for turn in conversation_history:
            if turn.role == "user":
                prompt += f"User: {turn.content}\n\n"
            elif turn.role == "assistant":
                prompt += f"Assistant: {turn.content}\n\n"
        
        prompt += "Assistant: "
        
        return prompt