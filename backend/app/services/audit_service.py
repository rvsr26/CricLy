import logging
from typing import Optional, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import AuditLog, User

logger = logging.getLogger(__name__)


class AuditService:
    @staticmethod
    async def log_action(
        db: AsyncSession,
        user: Optional[User],
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> AuditLog:
        audit_entry = AuditLog(
            user_id=user.id if user else None,
            username=user.username if user else "system",
            role=user.role.value if user and hasattr(user.role, 'value') else (str(user.role) if user else "system"),
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            metadata_json=metadata,
        )
        db.add(audit_entry)
        await db.flush()
        logger.info(f"[AUDIT] {action} by {audit_entry.username} ({audit_entry.role}) on {resource_type}:{resource_id}")
        return audit_entry
