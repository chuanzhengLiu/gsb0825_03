from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    recipes = relationship("Recipe", back_populates="owner", cascade="all, delete-orphan")
    brews = relationship("BrewSession", back_populates="user", cascade="all, delete-orphan")
    posts = relationship("Post", back_populates="user", cascade="all, delete-orphan")


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(200), nullable=False)
    method = Column(String(50), nullable=False)  # v60, french_press, aeropress, siphon
    is_preset = Column(Boolean, default=False)
    is_public = Column(Boolean, default=False)
    water_temp_c = Column(Float, default=93.0)
    coffee_weight_g = Column(Float, default=15.0)
    water_weight_g = Column(Float, default=250.0)
    grind_size = Column(String(50), default="中细研磨")  # descriptive
    total_time_seconds = Column(Integer, default=180)
    steps = Column(JSON, default=list)  # [{name, duration_seconds, target_water_g, note}]
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="recipes")
    brews = relationship("BrewSession", back_populates="recipe")


class BrewSession(Base):
    __tablename__ = "brew_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=True)

    bean_name = Column(String(200), nullable=True)
    bean_origin = Column(String(200), nullable=True)
    roast_level = Column(String(50), nullable=True)
    grind_size = Column(String(50), nullable=True)
    water_temp_c = Column(Float, nullable=True)
    coffee_weight_g = Column(Float, nullable=True)
    water_weight_g = Column(Float, nullable=True)
    beverage_weight_g = Column(Float, nullable=True)
    total_time_seconds = Column(Integer, nullable=True)
    extraction_yield = Column(Float, nullable=True)  # 萃取率 %

    # 风味自评 1-5
    acidity_score = Column(Integer, default=3)
    sweetness_score = Column(Integer, default=3)
    bitterness_score = Column(Integer, default=3)
    body_score = Column(Integer, default=3)
    overall_score = Column(Integer, default=3)
    notes = Column(Text, nullable=True)
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="brews")
    recipe = relationship("Recipe", back_populates="brews")


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    brew_id = Column(Integer, ForeignKey("brew_sessions.id"), nullable=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="posts")
