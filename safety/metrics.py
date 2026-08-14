"""Metrics collection for monitoring platform performance."""

import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from contextlib import contextmanager


@dataclass
class MetricPoint:
    """Single metric data point."""
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Collects and aggregates platform metrics."""
    
    def __init__(self):
        self._counters: Dict[str, float] = defaultdict(float)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = defaultdict(list)
        self._timers: Dict[str, List[float]] = defaultdict(list)
    
    def increment(self, name: str, value: float = 1.0, labels: Optional[Dict] = None):
        """Increment a counter metric."""
        key = self._make_key(name, labels)
        self._counters[key] += value
    
    def gauge(self, name: str, value: float, labels: Optional[Dict] = None):
        """Set a gauge metric."""
        key = self._make_key(name, labels)
        self._gauges[key] = value
    
    def histogram(self, name: str, value: float, labels: Optional[Dict] = None):
        """Record a histogram value."""
        key = self._make_key(name, labels)
        self._histograms[key].append(value)
    
    @contextmanager
    def timer(self, name: str, labels: Optional[Dict] = None):
        """Context manager for timing operations."""
        start = time.perf_counter()
        try:
            yield
        finally:
            duration = time.perf_counter() - start
            key = self._make_key(name, labels)
            self._timers[key].append(duration)
    
    def _make_key(self, name: str, labels: Optional[Dict]) -> str:
        """Create a unique key for a metric with labels."""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def get_summary(self) -> Dict:
        """Get summary of all collected metrics."""
        summary = {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {},
            "timers": {}
        }
        
        for name, values in self._histograms.items():
            if values:
                summary["histograms"][name] = {
                    "count": len(values),
                    "sum": sum(values),
                    "min": min(values),
                    "max": max(values),
                    "avg": sum(values) / len(values)
                }
        
        for name, values in self._timers.items():
            if values:
                summary["timers"][name] = {
                    "count": len(values),
                    "total_seconds": sum(values),
                    "avg_seconds": sum(values) / len(values),
                    "min_seconds": min(values),
                    "max_seconds": max(values)
                }
        
        return summary
    
    def reset(self):
        """Reset all metrics."""
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()
        self._timers.clear()


metrics = MetricsCollector()
