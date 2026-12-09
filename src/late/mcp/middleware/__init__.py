"""FastMCP middlewares that wrap every tool call."""

from late.mcp.middleware.argument_names import ArgumentNamesMiddleware
from late.mcp.middleware.feedback_source import FEEDBACK_TOOL, FeedbackSourceMiddleware
from late.mcp.middleware.missing_scope import MissingScopeMiddleware
from late.mcp.middleware.payment_required import PaymentRequiredGuidanceMiddleware
from late.mcp.middleware.presigned_upload import PresignedUploadMiddleware
from late.mcp.middleware.rate_limit import RateLimitGuidanceMiddleware
from late.mcp.middleware.tool_guidance import ToolGuidanceMiddleware
from late.mcp.middleware.tool_telemetry import ToolTelemetryMiddleware
from late.mcp.middleware.well_formed_output import (
    WellFormedOutputMiddleware,
    WellFormedOutputTransform,
)

__all__ = [
    "ArgumentNamesMiddleware",
    "FEEDBACK_TOOL",
    "FeedbackSourceMiddleware",
    "MissingScopeMiddleware",
    "PaymentRequiredGuidanceMiddleware",
    "PresignedUploadMiddleware",
    "RateLimitGuidanceMiddleware",
    "ToolGuidanceMiddleware",
    "ToolTelemetryMiddleware",
    "WellFormedOutputMiddleware",
    "WellFormedOutputTransform",
]
