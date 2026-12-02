"""
Zernio SDK - Python client for the Zernio API.

Schedule social media posts across multiple platforms.

All original ``Late*`` names are still available for backwards compatibility.
"""

from .client.binary_response import BinaryResponse
from .client.exceptions import (
    LateAPIError,
    LateAuthenticationError,
    LateConnectionError,
    LateError,
    LateForbiddenError,
    LateNotFoundError,
    LateRateLimitError,
    LateTimeoutError,
    LateTrackError,
    LateValidationError,
    ZernioAPIError,
    ZernioAuthenticationError,
    ZernioConnectionError,
    ZernioError,
    ZernioForbiddenError,
    ZernioNotFoundError,
    ZernioRateLimitError,
    ZernioTimeoutError,
    ZernioTrackError,
    ZernioValidationError,
)
from .client.late_client import Late, Zernio
from .client.track import TrackUser
from .enums import (
    CaptionTone,
    DayOfWeek,
    FacebookContentType,
    GoogleBusinessCTAType,
    InstagramContentType,
    MediaType,
    Platform,
    PostStatus,
    TikTokCommercialContentType,
    TikTokMediaType,
    TikTokPrivacyLevel,
    Visibility,
)

__version__ = "1.4.2218"

__all__ = [
    # Client
    "Zernio",
    "Late",
    "BinaryResponse",
    "TrackUser",
    # Enums - Core
    "Platform",
    "PostStatus",
    "MediaType",
    "Visibility",
    # Enums - Platform-specific
    "InstagramContentType",
    "FacebookContentType",
    "TikTokPrivacyLevel",
    "TikTokCommercialContentType",
    "TikTokMediaType",
    "GoogleBusinessCTAType",
    # Enums - Tools & Queue
    "CaptionTone",
    "DayOfWeek",
    # Exceptions - Zernio-branded
    "ZernioAPIError",
    "ZernioAuthenticationError",
    "ZernioConnectionError",
    "ZernioError",
    "ZernioForbiddenError",
    "ZernioNotFoundError",
    "ZernioRateLimitError",
    "ZernioTimeoutError",
    "ZernioTrackError",
    "ZernioValidationError",
    # Exceptions - Legacy (backwards-compatible)
    "LateAPIError",
    "LateAuthenticationError",
    "LateConnectionError",
    "LateError",
    "LateForbiddenError",
    "LateNotFoundError",
    "LateRateLimitError",
    "LateTimeoutError",
    "LateTrackError",
    "LateValidationError",
]
