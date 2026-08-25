from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from collections import defaultdict
from app.database import get_db
from app import models, schemas
from app.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/api/brews", tags=["brews"])


def estimate_extraction_yield(coffee_g: float, beverage_g: float) -> float:
    """基于经验公式近似估算萃取率：
    假设咖啡液中溶解固体 TDS ≈ 1.25 + 0.02 * 粉水比，然后
    EY% = TDS * 液重 / 粉重
    """
    if not coffee_g or not beverage_g or coffee_g <= 0 or beverage_g <= 0:
        return 0.0
    ratio = beverage_g / coffee_g
    tds = min(1.45, max(1.15, 1.25 + 0.02 * ratio))
    return round(tds * beverage_g / coffee_g, 2)


@router.get("", response_model=List[schemas.BrewSessionOut])
def list_brews(
    bean_name: str = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(models.BrewSession).filter(models.BrewSession.user_id == current_user.id)
    if bean_name:
        query = query.filter(models.BrewSession.bean_name.ilike(f"%{bean_name}%"))
    return query.order_by(models.BrewSession.created_at.desc()).all()


@router.post("", response_model=schemas.BrewSessionOut)
def create_brew(
    brew_in: schemas.BrewSessionCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = brew_in.model_dump()
    data["extraction_yield"] = estimate_extraction_yield(
        data.get("coffee_weight_g") or 0,
        data.get("beverage_weight_g") or 0,
    )
    brew = models.BrewSession(user_id=current_user.id, **data)
    db.add(brew)
    db.commit()
    db.refresh(brew)
    return brew


@router.get("/{brew_id}", response_model=schemas.BrewSessionOut)
def get_brew(
    brew_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brew = db.query(models.BrewSession).filter(models.BrewSession.id == brew_id).first()
    if not brew:
        raise HTTPException(status_code=404, detail="Brew session not found")
    if brew.user_id != current_user.id and not brew.is_public:
        raise HTTPException(status_code=403, detail="Not authorized")
    return brew


@router.put("/{brew_id}", response_model=schemas.BrewSessionOut)
def update_brew(
    brew_id: int,
    brew_in: schemas.BrewSessionUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brew = db.query(models.BrewSession).filter(
        models.BrewSession.id == brew_id,
        models.BrewSession.user_id == current_user.id,
    ).first()
    if not brew:
        raise HTTPException(status_code=404, detail="Brew session not found")
    update_data = brew_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(brew, key, value)
    brew.extraction_yield = estimate_extraction_yield(
        brew.coffee_weight_g or 0,
        brew.beverage_weight_g or 0,
    )
    db.commit()
    db.refresh(brew)
    return brew


@router.delete("/{brew_id}")
def delete_brew(
    brew_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brew = db.query(models.BrewSession).filter(
        models.BrewSession.id == brew_id,
        models.BrewSession.user_id == current_user.id,
    ).first()
    if not brew:
        raise HTTPException(status_code=404, detail="Brew session not found")
    db.delete(brew)
    db.commit()
    return {"ok": True}


@router.get("/insights/compare", response_model=List[schemas.BeanInsight])
def compare_brews(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brews = db.query(models.BrewSession).filter(
        models.BrewSession.user_id == current_user.id,
        models.BrewSession.bean_name != None,
    ).all()

    grouped = defaultdict(list)
    for b in brews:
        grouped[b.bean_name].append(b)

    insights = []
    for bean, sessions in grouped.items():
        scored = [s for s in sessions if s.overall_score is not None]
        if not scored:
            continue
        best = max(scored, key=lambda s: s.overall_score)
        avg = round(sum(s.overall_score for s in scored) / len(scored), 2)
        insights.append(schemas.BeanInsight(
            bean_name=bean,
            best_score=best.overall_score,
            avg_score=avg,
            best_params={
                "grind_size": best.grind_size,
                "water_temp_c": best.water_temp_c,
                "total_time_seconds": best.total_time_seconds,
                "coffee_weight_g": best.coffee_weight_g,
                "water_weight_g": best.water_weight_g,
            },
            sessions=[schemas.BrewCompareItem(
                id=s.id,
                bean_name=s.bean_name,
                grind_size=s.grind_size,
                water_temp_c=s.water_temp_c,
                total_time_seconds=s.total_time_seconds,
                overall_score=s.overall_score,
                extraction_yield=s.extraction_yield,
            ) for s in scored],
        ))
    insights.sort(key=lambda x: x.avg_score, reverse=True)
    return insights
