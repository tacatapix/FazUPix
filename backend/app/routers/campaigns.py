import secrets
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Campaign, User
from app.schemas.common import CampaignIn, CampaignOut

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _new_code() -> str:
    return secrets.token_urlsafe(6)[:10]


@router.get("", response_model=list[CampaignOut])
def list_campaigns(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[Campaign]:
    return (
        db.query(Campaign)
        .filter(Campaign.workspace_id == user.workspace_id)
        .order_by(Campaign.created_at.desc())
        .all()
    )


@router.post("", response_model=CampaignOut)
def create_campaign(
    payload: CampaignIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Campaign:
    camp = Campaign(
        workspace_id=user.workspace_id,
        short_code=_new_code(),
        **payload.model_dump(),
    )
    db.add(camp)
    db.commit()
    db.refresh(camp)
    return camp


@router.get("/{campaign_id}", response_model=CampaignOut)
def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Campaign:
    return _get(db, campaign_id, user)


@router.put("/{campaign_id}", response_model=CampaignOut)
def update_campaign(
    campaign_id: int,
    payload: CampaignIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Campaign:
    camp = _get(db, campaign_id, user)
    for k, v in payload.model_dump().items():
        setattr(camp, k, v)
    db.commit()
    db.refresh(camp)
    return camp


@router.delete("/{campaign_id}", status_code=204)
def delete_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    camp = _get(db, campaign_id, user)
    db.delete(camp)
    db.commit()


def _get(db: Session, campaign_id: int, user: User) -> Campaign:
    camp = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id, Campaign.workspace_id == user.workspace_id)
        .first()
    )
    if not camp:
        raise HTTPException(404, "Campanha não encontrada")
    return camp


# Rota pública de rastreio: /c/{short_code} → redireciona para wa.me
public_router = APIRouter(tags=["campaigns-public"])


@public_router.get("/c/{short_code}")
def track_click(short_code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    camp = db.query(Campaign).filter(Campaign.short_code == short_code).first()
    if not camp:
        raise HTTPException(404, "Link inválido")

    camp.stats = {**(camp.stats or {}), "clicks": (camp.stats or {}).get("clicks", 0) + 1}
    db.commit()

    phone = camp.target_phone or ""
    params = {"text": camp.prefilled_message} if camp.prefilled_message else {}
    qs = f"?{urlencode(params)}" if params else ""
    target = f"https://wa.me/{phone}{qs}"
    return RedirectResponse(target, status_code=302)
