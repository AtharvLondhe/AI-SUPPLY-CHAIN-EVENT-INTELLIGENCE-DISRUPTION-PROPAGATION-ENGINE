from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.graph_service import (
    build_graph,
    find_dependency_paths,
    get_neighbors,
    graph_summary,
    traverse,
)

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/summary")
def get_graph_summary(db: Session = Depends(get_db)):
    """Return node and relationship counts across the supply-chain dependency graph."""
    g = build_graph(db)
    return graph_summary(g)


@router.get("/neighbors/{entity_id}")
def entity_neighbors(entity_id: str, db: Session = Depends(get_db)):
    """Return direct incoming and outgoing dependencies for a supply-chain entity."""
    g = build_graph(db)
    result = get_neighbors(g, entity_id)
    if result is None:
        raise HTTPException(404, f"Entity '{entity_id}' not found in the supply-chain graph")
    return result


@router.get("/upstream/{entity_id}")
def entity_upstream(
    entity_id: str,
    max_depth: int = Query(3, ge=1, le=6),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Trace upstream dependencies feeding into an entity up to max_depth hops."""
    g = build_graph(db)
    result = traverse(g, entity_id, direction="upstream", max_depth=max_depth, limit=limit)
    if result is None:
        raise HTTPException(404, f"Entity '{entity_id}' not found in the supply-chain graph")
    return result


@router.get("/downstream/{entity_id}")
def entity_downstream(
    entity_id: str,
    max_depth: int = Query(3, ge=1, le=6),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Trace downstream entities exposed to an event, supplier, facility, or component."""
    g = build_graph(db)
    result = traverse(g, entity_id, direction="downstream", max_depth=max_depth, limit=limit)
    if result is None:
        raise HTTPException(404, f"Entity '{entity_id}' not found in the supply-chain graph")
    return result


@router.get("/path")
def dependency_path(
    source_id: str = Query(..., description="Starting entity ID (e.g., EVT00001, SUP0001, FAC0001)"),
    target_id: str = Query(..., description="Target entity ID (e.g., SKU-00001, ORD00001)"),
    max_depth: int = Query(6, ge=1, le=8),
    max_paths: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    """Find directed dependency paths between two supply-chain entities."""
    g = build_graph(db)
    result = find_dependency_paths(g, source_id, target_id, max_depth=max_depth, max_paths=max_paths)
    if "missing" in result:
        raise HTTPException(404, f"Unknown graph entity ID(s): {', '.join(result['missing'])}")
    return result
