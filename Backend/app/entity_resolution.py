import re
from difflib import SequenceMatcher

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CanonicalEntity, EntityAlias, Facility, Product, ProductPart, Shipment, Supplier

_CORP_SUFFIXES = {"inc", "incorporated", "ltd", "limited", "llc", "corp", "corporation", "co", "gmbh", "plc", "pvt"}


def normalize_name(value: str) -> str:
    """Normalize an entity name for exact and fuzzy comparison."""
    cleaned = re.sub(r"[^a-z0-9\s]", " ", value.lower())
    tokens = [tok for tok in cleaned.split() if tok]
    return " ".join(tokens)


def strip_corporate_suffixes(normalized: str) -> str:
    tokens = [tok for tok in normalized.split() if tok not in _CORP_SUFFIXES]
    return " ".join(tokens) or normalized


def confidence_level(score: float) -> str:
    if score >= 0.85:
        return "High"
    if score >= 0.60:
        return "Medium"
    return "Low"


def _upsert_canonical(
    db: Session,
    canonical_id: str,
    entity_type: str,
    canonical_name: str,
    source_table: str,
    source_id: str,
    city: str | None = None,
    country: str | None = None,
) -> bool:
    existing = db.get(CanonicalEntity, canonical_id)
    created = existing is None
    if existing is None:
        db.add(
            CanonicalEntity(
                canonical_id=canonical_id,
                entity_type=entity_type,
                canonical_name=canonical_name,
                source_table=source_table,
                source_id=source_id,
                city=city,
                country=country,
                confidence=1.0,
            )
        )
    else:
        existing.entity_type = entity_type
        existing.canonical_name = canonical_name
        existing.source_table = source_table
        existing.source_id = source_id
        existing.city = city
        existing.country = country
    db.flush()

    for alias_text in {canonical_name, source_id}:
        norm = normalize_name(alias_text)
        if not norm:
            continue
        alias_exists = db.scalar(
            select(EntityAlias).where(
                EntityAlias.canonical_id == canonical_id,
                EntityAlias.normalized_name == norm,
            )
        )
        if alias_exists is None:
            db.add(
                EntityAlias(
                    canonical_id=canonical_id,
                    alias_name=alias_text,
                    normalized_name=norm,
                    source="master_sync",
                    confidence=1.0,
                )
            )
    return created


def sync_canonical_entities(db: Session) -> dict:
    """Populate canonical entities and default aliases from master supply-chain tables."""
    created = 0
    total = 0

    for sup in db.scalars(select(Supplier)).all():
        total += 1
        if _upsert_canonical(
            db, f"ENT-{sup.supplier_id}", "supplier", sup.supplier_name, "suppliers", sup.supplier_id, sup.city, sup.country
        ):
            created += 1

    for fac in db.scalars(select(Facility)).all():
        total += 1
        if _upsert_canonical(
            db, f"ENT-{fac.facility_id}", "facility", fac.facility_name, "facilities", fac.facility_id, fac.city, fac.country
        ):
            created += 1

    for prod in db.scalars(select(Product)).all():
        total += 1
        if _upsert_canonical(
            db, f"ENT-{prod.sku}", "product", prod.product_name, "products", prod.sku
        ):
            created += 1

    bom_parts = set(db.scalars(select(ProductPart.part_number)).all())
    ship_parts = set(db.scalars(select(Shipment.part_number)).all())
    for part in sorted(bom_parts | ship_parts):
        total += 1
        if _upsert_canonical(db, f"ENT-{part}", "component", part, "components", part):
            created += 1

    db.commit()
    return {"synced": total, "created": created, "updated": total - created}


def _score_candidate(
    raw_query: str,
    norm_query: str,
    base_query: str,
    entity: CanonicalEntity,
    aliases: list[EntityAlias],
    city: str | None,
    country: str | None,
) -> dict:
    reasons: list[str] = []

    if raw_query.strip().upper() in {entity.canonical_id.upper(), entity.source_id.upper()}:
        return {
            "canonical_id": entity.canonical_id,
            "entity_type": entity.entity_type,
            "canonical_name": entity.canonical_name,
            "source_id": entity.source_id,
            "city": entity.city,
            "country": entity.country,
            "confidence": 1.0,
            "confidence_level": "High",
            "match_method": "exact_id",
            "evidence": [f"Exact identifier match with {entity.source_id}"],
        }

    norm_canonical = normalize_name(entity.canonical_name)
    if norm_query and norm_query == norm_canonical:
        return {
            "canonical_id": entity.canonical_id,
            "entity_type": entity.entity_type,
            "canonical_name": entity.canonical_name,
            "source_id": entity.source_id,
            "city": entity.city,
            "country": entity.country,
            "confidence": 1.0,
            "confidence_level": "High",
            "match_method": "exact_name",
            "evidence": [f"Exact normalized name match with '{entity.canonical_name}'"],
        }

    for alias in aliases:
        if norm_query and norm_query == alias.normalized_name:
            conf = round(float(alias.confidence), 3)
            return {
                "canonical_id": entity.canonical_id,
                "entity_type": entity.entity_type,
                "canonical_name": entity.canonical_name,
                "source_id": entity.source_id,
                "city": entity.city,
                "country": entity.country,
                "confidence": conf,
                "confidence_level": confidence_level(conf),
                "match_method": "alias",
                "evidence": [f"Matched registered alias '{alias.alias_name}' (source: {alias.source})"],
            }

    best_sim = SequenceMatcher(None, base_query, strip_corporate_suffixes(norm_canonical)).ratio()
    matched_label = entity.canonical_name
    for alias in aliases:
        sim = SequenceMatcher(None, base_query, strip_corporate_suffixes(alias.normalized_name)).ratio()
        if sim > best_sim:
            best_sim = sim
            matched_label = alias.alias_name

    q_tokens = set(base_query.split())
    c_tokens = set(strip_corporate_suffixes(norm_canonical).split())
    token_overlap = len(q_tokens & c_tokens) / max(len(q_tokens | c_tokens), 1)
    score = 0.75 * best_sim + 0.25 * token_overlap

    if best_sim > 0.4:
        reasons.append(f"Name similarity {best_sim:.2f} against '{matched_label}'")
    if city and entity.city and city.strip().lower() == entity.city.strip().lower():
        score = min(1.0, score + 0.08)
        reasons.append(f"City match ({entity.city})")
    if country and entity.country and country.strip().lower() == entity.country.strip().lower():
        score = min(1.0, score + 0.05)
        reasons.append(f"Country match ({entity.country})")

    score = round(score, 3)
    return {
        "canonical_id": entity.canonical_id,
        "entity_type": entity.entity_type,
        "canonical_name": entity.canonical_name,
        "source_id": entity.source_id,
        "city": entity.city,
        "country": entity.country,
        "confidence": score,
        "confidence_level": confidence_level(score),
        "match_method": "fuzzy",
        "evidence": reasons or ["Low lexical similarity"],
    }


def resolve_entity_name(
    db: Session,
    name: str,
    entity_type: str | None = None,
    city: str | None = None,
    country: str | None = None,
    min_confidence: float = 0.55,
    limit: int = 5,
) -> dict:
    """Resolve an input entity name or code to ranked canonical entity candidates."""
    if (db.scalar(select(func.count(CanonicalEntity.canonical_id))) or 0) == 0:
        sync_canonical_entities(db)

    stmt = select(CanonicalEntity)
    if entity_type:
        stmt = stmt.where(CanonicalEntity.entity_type == entity_type)
    entities = db.scalars(stmt).all()

    aliases_by_id: dict[str, list[EntityAlias]] = {}
    for alias in db.scalars(select(EntityAlias)).all():
        aliases_by_id.setdefault(alias.canonical_id, []).append(alias)

    norm_query = normalize_name(name)
    base_query = strip_corporate_suffixes(norm_query)
    scored = [
        _score_candidate(name, norm_query, base_query, ent, aliases_by_id.get(ent.canonical_id, []), city, country)
        for ent in entities
    ]
    scored.sort(key=lambda item: item["confidence"], reverse=True)
    top = scored[:limit]
    best = top[0] if top and top[0]["confidence"] >= min_confidence else None
    return {
        "query": name,
        "resolved": best is not None,
        "match": best,
        "candidates": top,
    }
