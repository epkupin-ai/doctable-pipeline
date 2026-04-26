"""Cost tracking for Claude Vision API calls."""

from config import VISION_COST_PER_CALL_USD


class CostTracker:
    """Track Vision API usage per extraction session."""

    def __init__(self, cost_per_call=None):
        """Initialize cost tracker."""
        if cost_per_call is None:
            cost_per_call = VISION_COST_PER_CALL_USD
        self.cost_per_call = cost_per_call
        self.total_api_calls = 0
        self.successful_calls = 0
        self.failed_calls = 0
        self.retry_attempts = 0

    def record_api_call(self, success, is_retry=False):
        """Record one API attempt."""
        self.total_api_calls += 1
        if success:
            self.successful_calls += 1
        else:
            self.failed_calls += 1
        if is_retry:
            self.retry_attempts += 1

    def get_summary(self):
        """Return cost summary dictionary."""
        return {
            "total_api_calls": self.total_api_calls,
            "successful_calls": self.successful_calls,
            "failed_calls": self.failed_calls,
            "retry_attempts": self.retry_attempts,
            "estimated_cost_usd": round(self.total_api_calls * self.cost_per_call, 4),
        }

    def reset(self):
        """Reset counters for new session."""
        self.total_api_calls = 0
        self.successful_calls = 0
        self.failed_calls = 0
        self.retry_attempts = 0
