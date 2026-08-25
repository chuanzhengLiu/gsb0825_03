from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import or_
from app.database import get_db
from app import models, schemas
from app.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/api/recipes", tags=["recipes"])

DEFAULT_PRESETS = [
    {
        "name": "经典 V60 三段式",
        "method": "v60",
        "water_temp_c": 92.0,
        "coffee_weight_g": 15.0,
        "water_weight_g": 240.0,
        "grind_size": "中细研磨",
        "total_time_seconds": 150,
        "description": "经典三段注水，突出酸甜与层次感。",
        "steps": [
            {"name": "闷蒸", "duration_seconds": 30, "target_water_g": 30, "note": "绕圈注水 30g，让咖啡粉排气"},
            {"name": "第一段注水", "duration_seconds": 40, "target_water_g": 120, "note": "小水流绕圈注水至 120g"},
            {"name": "第二段注水", "duration_seconds": 40, "target_water_g": 200, "note": "中水流绕圈注水至 200g"},
            {"name": "收尾", "duration_seconds": 40, "target_water_g": 240, "note": "中心注水至 240g，等待流尽"},
        ],
    },
    {
        "name": "法压壶浓郁版",
        "method": "french_press",
        "water_temp_c": 94.0,
        "coffee_weight_g": 20.0,
        "water_weight_g": 300.0,
        "grind_size": "中粗研磨",
        "total_time_seconds": 240,
        "description": "浸泡式萃取，醇厚度高。",
        "steps": [
            {"name": "注水", "duration_seconds": 30, "target_water_g": 300, "note": "一次性倒入 300g 热水"},
            {"name": "浸泡", "duration_seconds": 180, "target_water_g": 300, "note": "盖上盖子，不要压下"},
            {"name": "破渣搅拌", "duration_seconds": 15, "target_water_g": 300, "note": "用勺子破渣并搅拌"},
            {"name": "压滤", "duration_seconds": 15, "target_water_g": 300, "note": "缓慢压下滤网"},
        ],
    },
    {
        "name": "爱乐压快速版",
        "method": "aeropress",
        "water_temp_c": 85.0,
        "coffee_weight_g": 15.0,
        "water_weight_g": 225.0,
        "grind_size": "中细研磨",
        "total_time_seconds": 90,
        "description": "快速加压萃取，口感干净。",
        "steps": [
            {"name": "注水搅拌", "duration_seconds": 30, "target_water_g": 225, "note": "注入热水并搅拌 10 秒"},
            {"name": "浸泡", "duration_seconds": 45, "target_water_g": 225, "note": "静置浸泡"},
            {"name": "加压", "duration_seconds": 15, "target_water_g": 225, "note": "匀速压下活塞"},
        ],
    },
    {
        "name": "虹吸壶仪式版",
        "method": "siphon",
        "water_temp_c": 90.0,
        "coffee_weight_g": 20.0,
        "water_weight_g": 300.0,
        "grind_size": "中细研磨",
        "total_time_seconds": 120,
        "description": "虹吸萃取，风味清晰明亮。",
        "steps": [
            {"name": "加热下壶", "duration_seconds": 60, "target_water_g": 300, "note": "等待水上升至粉仓"},
            {"name": "搅拌萃取", "duration_seconds": 45, "target_water_g": 300, "note": "倒入咖啡粉并轻柔搅拌"},
            {"name": "回流冷却", "duration_seconds": 15, "target_water_g": 300, "note": "移开火源，咖啡液回流"},
        ],
    },
]


def ensure_presets(db: Session):
    if db.query(models.Recipe).filter(models.Recipe.is_preset == True).first():
        return
    for preset in DEFAULT_PRESETS:
        db.add(models.Recipe(
            owner_id=None,
            is_preset=True,
            is_public=True,
            **preset,
        ))
    db.commit()


@router.get("", response_model=List[schemas.RecipeOut])
def list_recipes(
    method: str = None,
    include_presets: bool = True,
    current_user: models.User = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    ensure_presets(db)
    query = db.query(models.Recipe)
    filters = []
    if current_user:
        filters.append(models.Recipe.owner_id == current_user.id)
        filters.append(models.Recipe.is_public == True)
    else:
        filters.append(models.Recipe.is_public == True)
    if include_presets:
        filters.append(models.Recipe.is_preset == True)
    query = query.filter(or_(*filters))
    if method:
        query = query.filter(models.Recipe.method == method)
    return query.order_by(models.Recipe.created_at.desc()).all()


@router.post("", response_model=schemas.RecipeOut, status_code=status.HTTP_201_CREATED)
def create_recipe(
    recipe_in: schemas.RecipeCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = models.Recipe(owner_id=current_user.id, **recipe_in.model_dump())
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


@router.get("/{recipe_id}", response_model=schemas.RecipeOut)
def get_recipe(
    recipe_id: int,
    current_user: models.User = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    if recipe.is_preset:
        return recipe
    if not recipe.is_public and (not current_user or recipe.owner_id != current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized to view this recipe")
    return recipe


@router.put("/{recipe_id}", response_model=schemas.RecipeOut)
def update_recipe(
    recipe_id: int,
    recipe_in: schemas.RecipeUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(models.Recipe).filter(
        models.Recipe.id == recipe_id,
        models.Recipe.owner_id == current_user.id,
    ).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    update_data = recipe_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(recipe, key, value)
    db.commit()
    db.refresh(recipe)
    return recipe


@router.delete("/{recipe_id}")
def delete_recipe(
    recipe_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(models.Recipe).filter(
        models.Recipe.id == recipe_id,
        models.Recipe.owner_id == current_user.id,
    ).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    db.delete(recipe)
    db.commit()
    return {"ok": True}
