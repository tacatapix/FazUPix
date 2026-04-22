from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models import User, UserRole
from app.schemas.common import TeamMemberIn, TeamMemberOut

router = APIRouter(prefix="/team", tags=["team"])


@router.get("", response_model=list[TeamMemberOut])
def list_members(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[User]:
    return db.query(User).filter(User.workspace_id == user.workspace_id).all()


@router.post("", response_model=TeamMemberOut)
def add_member(
    payload: TeamMemberIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> User:
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(400, "E-mail já em uso")
    try:
        role = UserRole(payload.role)
    except ValueError:
        raise HTTPException(400, "Role inválido")
    member = User(
        workspace_id=user.workspace_id,
        email=payload.email,
        name=payload.name,
        password_hash=hash_password(payload.password),
        role=role,
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}", status_code=204)
def remove_member(
    member_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_admin),
) -> None:
    member = (
        db.query(User)
        .filter(User.id == member_id, User.workspace_id == user.workspace_id)
        .first()
    )
    if not member:
        raise HTTPException(404, "Membro não encontrado")
    if member.id == user.id:
        raise HTTPException(400, "Você não pode se remover")
    db.delete(member)
    db.commit()
