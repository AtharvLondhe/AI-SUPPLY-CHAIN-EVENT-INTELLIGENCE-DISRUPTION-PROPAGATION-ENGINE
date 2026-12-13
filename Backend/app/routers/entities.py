from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.entity_resolution import normalize_name, resolve_entity_name, sync_canonical_entities
from app.models import CanonicalEntity, EntityAlias

router = APIRouter(prefix="/entities", tags=["entities"])

EntityType = Literal["supplier", "facility", "product", "component"]


class AliasIn(BaseModel):
    canonical_id: str = Field(min_length=2, max_length=40)
    alias_name: str = Field(min_length=2, max_length=150)
    source: str = Field(default="manual", max_length=50)
    confidence: float = Field(default=0.95, ge=0.0, le=1.0)


class ResolveIn(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    entity_type: EntityType | None = None
    city: str | None = None
    country: str | None = None
    min_confidence: float = Field(default=0.55, ge=0.0, le=1.0)
    limit: int = Field(default=5, ge=1, le=20)


def _entity_dict(ent: CanonicalEntity, aliases: list[EntityAlias] | None = None) -> dict:
    out = {c.name: getattr(ent, c.name) for c in ent.__table__.columns}
    if aliases is not None:
        out["aliases"] = [
            {
                "id": a.id,
                "alias_name": a.alias_name,
                "source": a.source,
                "confidence": a.confidence,
            }
            for a in aliases
        ]
    return out


@router.post("/sync")
def sync_entities(db: Session = Depends(get_db)):
    """Build or refresh canonical entities and default aliases from master tables."""
    return sync_canonical_entities(db)


@router.get("")
def list_entities(
    entity_type: EntityType | None = None,
    q: str | None = Query(None, description="Search by canonical name or source ID"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(CanonicalEntity)
    if entity_type:
        query = query.where(CanonicalEntity.entity_type == entity_type)
    if q:
        pattern = f"%{q}%"
        query = query.where(
            or_(
                CanonicalEntity.canonical_name.ilike(pattern),
                CanonicalEntity.source_id.ilike(pattern),
                CanonicalEntity.canonical_id.ilike(pattern),
            )
        )
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    rows = db.scalars(query.order_by(CanonicalEntity.canonical_id).limit(limit).offset(offset)).all()
    return {"total": total, "limit": limit, "offset": offset, "items": [_entity_dict(r) for r in rows]}


@router.get("/{canonical_id}")
def get_entity(canonical_id: str, db: Session = Depends(get_db)):
    entity = db.get(CanonicalEntity, canonical_id)
    if entity is None:
        raise HTTPException(404, f"Canonical entity '{canonical_id}' not found")
    aliases = db.scalars(select(EntityAlias).where(EntityAlias.canonical_id == canonical_id)).all()
    return _entity_dict(entity, aliases)


@router.post("/aliases", status_code=201)
def create_alias(body: AliasIn, db: Session = Depends(get_db)):
    """Register an alternative name or code for an existing canonical entity."""
    entity = db.get(CanonicalEntity, body.canonical_id)
    if entity is None:
        raise HTTPException(404, f"Canonical entity '{body.canonical_id}' not found")
    norm = normalize_name(body.alias_name)
    if not norm:
        raise HTTPException(422, "Alias name must contain alphanumeric characters")
    existing = db.scalar(
        select(EntityAlias).where(
            EntityAlias.canonical_id == body.canonical_id,
            EntityAlias.normalized_name == norm,
        )
    )
    if existing is not None:
        raise HTTPException(409, f"Alias '{body.alias_name}' is already mapped to '{body.canonical_id}'")
    alias = EntityAlias(
        canonical_id=body.canonical_id,
        alias_name=body.alias_name.strip(),
        normalized_name=norm,
        source=body.source,
        confidence=body.confidence,
    )
    db.add(alias)
    db.commit()
    db.refresh(alias)
    return {
        "id": alias.id,
        "canonical_id": alias.canonical_id,
        "alias_name": alias.alias_name,
        "source": alias.source,
        "confidence": alias.confidence,
    }


@router.post("/resolve")
def resolve_entity(body: ResolveIn, db: Session = Depends(get_db)):
    """Resolve an organization, facility, product, or component name to a canonical entity."""
    return resolve_entity_name(
        db=db,
        name=body.name,
        entity_type=body.entity_type,
        city=body.city,
        country=body.country,
        min_confidence=body.min_confidence,
        limit=body.limit,
    )
