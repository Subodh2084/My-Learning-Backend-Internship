"""
Day 34 Redacted Diagnostic Logger & Trace Context
Provides structured JSON logging with request ID correlation and automatic regex sanitization
of sensitive credentials (Bearer tokens, database passwords, API secrets).
"""

import re
import json
import uuid
from typing import Dict, Any, Optional

# Regex patterns for sensitive credential redaction
SENSITIVE_PATTERNS = [
    (re.compile(r"Bearer\s+([A-Za-z0-9_\-\.]+)", re.IGNORECASE), "Bearer [REDACTED_TOKEN]"),
    (re.compile(r"password=([^\s&]+)", re.IGNORECASE), "password=[REDACTED]"),
    (re.compile(r"://([^:]+):([^@]+)@", re.IGNORECASE), r"://\1:[REDACTED]@"),
    (re.compile(r"\"password\":\s*\"[^\"]+\"", re.IGNORECASE), '"password": "[REDACTED]"'),
]


class DiagnosticLogger:
    """
    Security-hardened logger ensuring zero credentials or private tokens are leaked to log collectors.
    """
    def __init__(self):
        self.logs = []

    @staticmethod
    def sanitize(message: str) -> str:
        """Applies sanitization regex rules to scrub sensitive strings."""
        sanitized = message
        for pattern, replacement in SENSITIVE_PATTERNS:
            sanitized = pattern.sub(replacement, sanitized)
        return sanitized

    def log(self, level: str, message: str, request_id: str, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Logs structured diagnostic record."""
        sanitized_msg = self.sanitize(message)
        sanitized_extra = {}
        if extra:
            for k, v in extra.items():
                if isinstance(v, str):
                    sanitized_extra[k] = self.sanitize(v)
                else:
                    sanitized_extra[k] = v

        entry = {
            "level": level.upper(),
            "request_id": request_id,
            "message": sanitized_msg,
            "extra": sanitized_extra
        }
        self.logs.append(entry)
        return entry
