"""
apps/audit/services.py

Service-layer helper for immutable business audit logging.
"""

from __future__ import annotations

from typing import Any
from uuid import NAMESPACE_URL, UUID, uuid5

from apps.audit.models import AuditLog


class AuditService:
    """
    Central audit logging entrypoint for business events.
    """

    @staticmethod
    def _normalize_target_id(target_id: Any) -> UUID:
        """
        Convert supported ID inputs to UUID for AuditLog.target_id.

        Args:
            target_id (Any): Input identifier.

        Returns:
            UUID: Parsed or deterministically generated UUID.
        """
        if isinstance(target_id, UUID):
            return target_id
        try:
            return UUID(str(target_id))
        except (TypeError, ValueError):
            return uuid5(NAMESPACE_URL, str(target_id))

    @classmethod
    def log(
        cls,
        *,
        company=None,
        actor=None,
        action: str,
        target_type: str,
        target_id: Any,
        metadata: dict[str, Any] | None = None,
    ) -> AuditLog:
        """
        Write immutable business-level audit entry.

        Args:
            company: Company instance or None for global/system action.
            actor: User instance or None for system action.
            action (str): Action key.
            target_type (str): Logical target domain/entity type.
            target_id (Any): Target identifier convertible to UUID.
            metadata (dict[str, Any] | None): Structured context payload.

        Returns:
            AuditLog: Persisted audit log instance.
        """
        return AuditLog.objects.create(
            company=company,
            actor=actor,
            action=action,
            target_type=target_type,
            target_id=cls._normalize_target_id(target_id),
            metadata=metadata or {},
        )
