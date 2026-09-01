from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.db.session import get_db
from app.db.models import User, UserRole, AuditLog
from app.schemas.schemas import UserOut, AuditLogOut
from app.core.dependencies import require_admin
from app.services.audit_service import AuditService

router = APIRouter(prefix="/admin", tags=["Admin & Governance"])


@router.get("/users", response_model=List[UserOut])
async def list_all_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    return result.scalars().all()


@router.get("/scorers", response_model=List[UserOut])
async def list_scorers(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    result = await db.execute(
        select(User).where(User.role.in_([UserRole.ADMIN, UserRole.SCORER, UserRole.ANALYST]))
    )
    return result.scalars().all()


@router.put("/users/{user_id}/role", response_model=UserOut)
async def update_user_role(
    user_id: UUID,
    role: UserRole,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    result = await db.execute(select(User).where(User.id == user_id))
    target_user = result.scalar_one_or_none()
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")

    old_role = target_user.role
    target_user.role = role
    await db.flush()

    await AuditService.log_action(
        db, current_user, "CHANGE_USER_ROLE", "user", str(user_id),
        {"username": target_user.username, "old_role": str(old_role), "new_role": str(role)}
    )
    return target_user


@router.get("/audit-logs", response_model=List[AuditLogOut])
async def list_audit_logs(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    result = await db.execute(
        select(AuditLog).order_by(desc(AuditLog.timestamp)).limit(limit)
    )
    return result.scalars().all()
