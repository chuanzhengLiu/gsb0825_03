from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.auth import get_current_user, get_optional_user

router = APIRouter(prefix="/api/social", tags=["social"])


@router.get("/posts", response_model=List[schemas.PostOut])
def list_posts(
    current_user: models.User = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    posts = db.query(models.Post).filter(models.Post.is_public == True).order_by(models.Post.created_at.desc()).all()
    results = []
    for p in posts:
        out = schemas.PostOut.model_validate(p)
        out.username = p.user.username
        results.append(out)
    return results


@router.post("/posts", response_model=schemas.PostOut)
def create_post(
    post_in: schemas.PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if post_in.brew_id:
        brew = db.query(models.BrewSession).filter(
            models.BrewSession.id == post_in.brew_id,
            models.BrewSession.user_id == current_user.id,
        ).first()
        if not brew:
            raise HTTPException(status_code=404, detail="Brew session not found")
    post = models.Post(user_id=current_user.id, **post_in.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    out = schemas.PostOut.model_validate(post)
    out.username = post.user.username
    return out


@router.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id,
        models.Post.user_id == current_user.id,
    ).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    db.delete(post)
    db.commit()
    return {"ok": True}
