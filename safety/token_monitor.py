"""Token usage monitoring for LLM cost management."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict


@dataclass
class TokenUsage:
    """Record of token usage for a single request."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model: str
    timestamp: datetime = field(default_factory=datetime.now)
    estimated_cost: float = 0.0


class TokenMonitor:
    """Monitors and tracks LLM token usage for cost management."""
    
    PRICING = {
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-4o": {"input": 0.005, "output": 0.015},
    }
    
    def __init__(self, budget_limit: Optional[float] = None):
        """
        Initialize token monitor.
        
        Args:
            budget_limit: Optional monthly budget limit in USD
        """
        self.budget_limit = budget_limit
        self._usage_history: List[TokenUsage] = []
        self._daily_usage: Dict[str, int] = defaultdict(int)
    
    def record_usage(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str = "gpt-3.5-turbo"
    ) -> TokenUsage:
        """
        Record token usage from an LLM request.
        
        Args:
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            model: Model name
        
        Returns:
            TokenUsage record
        """
        total = prompt_tokens + completion_tokens
        cost = self._calculate_cost(prompt_tokens, completion_tokens, model)
        
        usage = TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total,
            model=model,
            estimated_cost=cost
        )
        
        self._usage_history.append(usage)
        
        date_key = datetime.now().strftime("%Y-%m-%d")
        self._daily_usage[date_key] += total
        
        return usage
    
    def _calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str
    ) -> float:
        """Calculate estimated cost for token usage."""
        pricing = self.PRICING.get(model, self.PRICING["gpt-3.5-turbo"])
        input_cost = (prompt_tokens / 1000) * pricing["input"]
        output_cost = (completion_tokens / 1000) * pricing["output"]
        return input_cost + output_cost
    
    def get_total_usage(self) -> Dict:
        """Get total token usage statistics."""
        if not self._usage_history:
            return {
                "total_tokens": 0,
                "total_cost": 0.0,
                "request_count": 0
            }
        
        return {
            "total_tokens": sum(u.total_tokens for u in self._usage_history),
            "total_cost": sum(u.estimated_cost for u in self._usage_history),
            "request_count": len(self._usage_history),
            "avg_tokens_per_request": sum(u.total_tokens for u in self._usage_history) / len(self._usage_history)
        }
    
    def get_daily_usage(self, days: int = 7) -> Dict[str, int]:
        """Get daily token usage for the last N days."""
        cutoff = datetime.now() - timedelta(days=days)
        return {
            date: tokens
            for date, tokens in self._daily_usage.items()
            if datetime.strptime(date, "%Y-%m-%d") >= cutoff
        }
    
    def check_budget(self) -> Dict:
        """Check current spending against budget."""
        total = self.get_total_usage()
        current_cost = total["total_cost"]
        
        result = {
            "current_cost": current_cost,
            "budget_limit": self.budget_limit,
            "within_budget": True,
            "remaining": None,
            "usage_percentage": None
        }
        
        if self.budget_limit:
            result["within_budget"] = current_cost <= self.budget_limit
            result["remaining"] = max(0, self.budget_limit - current_cost)
            result["usage_percentage"] = (current_cost / self.budget_limit) * 100
        
        return result
    
    def get_usage_by_model(self) -> Dict[str, Dict]:
        """Get token usage broken down by model."""
        by_model: Dict[str, Dict] = defaultdict(lambda: {"tokens": 0, "cost": 0.0, "requests": 0})
        
        for usage in self._usage_history:
            by_model[usage.model]["tokens"] += usage.total_tokens
            by_model[usage.model]["cost"] += usage.estimated_cost
            by_model[usage.model]["requests"] += 1
        
        return dict(by_model)
