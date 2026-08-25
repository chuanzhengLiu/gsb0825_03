from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ------------------ User ------------------
class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    display_name: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    bio: Optional[str] = None


class UserOut(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ------------------ Recipe Step ------------------
class RecipeStep(BaseModel):
    name: str
    duration_seconds: int = Field(..., ge=0)
    target_water_g: Optional[float] = None
    note: Optional[str] = None


# ------------------ Recipe ------------------
class RecipeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    method: str = Field(..., pattern="^(v60|french_press|aeropress|siphon|chemex|kalita|other)$")
    is_public: bool = False
    water_temp_c: float = Field(..., ge=0, le=100)
    coffee_weight_g: float = Field(..., gt=0)
    water_weight_g: float = Field(..., gt=0)
    grind_size: str = Field(default="中细研磨", max_length=50)
    total_time_seconds: int = Field(..., gt=0)
    steps: List[RecipeStep]
    description: Optional[str] = None


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    name: Optional[str] = None
    method: Optional[str] = None
    is_public: Optional[bool] = None
    water_temp_c: Optional[float] = None
    coffee_weight_g: Optional[float] = None
    water_weight_g: Optional[float] = None
    grind_size: Optional[str] = None
    total_time_seconds: Optional[int] = None
    steps: Optional[List[RecipeStep]] = None
    description: Optional[str] = None


class RecipeOut(RecipeBase):
    id: int
    owner_id: Optional[int]
    is_preset: bool
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# ------------------ Brew Session ------------------
class BrewSessionBase(BaseModel):
    recipe_id: Optional[int] = None
    bean_name: Optional[str] = None
    bean_origin: Optional[str] = None
    roast_level: Optional[str] = None
    grind_size: Optional[str] = None
    water_temp_c: Optional[float] = None
    coffee_weight_g: Optional[float] = None
    water_weight_g: Optional[float] = None
    beverage_weight_g: Optional[float] = None
    total_time_seconds: Optional[int] = None
    acidity_score: int = Field(default=3, ge=1, le=5)
    sweetness_score: int = Field(default=3, ge=1, le=5)
    bitterness_score: int = Field(default=3, ge=1, le=5)
    body_score: int = Field(default=3, ge=1, le=5)
    overall_score: int = Field(default=3, ge=1, le=5)
    notes: Optional[str] = None
    is_public: bool = False


class BrewSessionCreate(BrewSessionBase):
    pass


class BrewSessionUpdate(BaseModel):
    bean_name: Optional[str] = None
    bean_origin: Optional[str] = None
    roast_level: Optional[str] = None
    grind_size: Optional[str] = None
    water_temp_c: Optional[float] = None
    coffee_weight_g: Optional[float] = None
    water_weight_g: Optional[float] = None
    beverage_weight_g: Optional[float] = None
    total_time_seconds: Optional[int] = None
    acidity_score: Optional[int] = None
    sweetness_score: Optional[int] = None
    bitterness_score: Optional[int] = None
    body_score: Optional[int] = None
    overall_score: Optional[int] = None
    notes: Optional[str] = None
    is_public: Optional[bool] = None


class BrewSessionOut(BrewSessionBase):
    id: int
    user_id: int
    extraction_yield: Optional[float]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class BrewCompareItem(BaseModel):
    id: int
    bean_name: Optional[str]
    grind_size: Optional[str]
    water_temp_c: Optional[float]
    total_time_seconds: Optional[int]
    overall_score: int
    extraction_yield: Optional[float]


class BeanInsight(BaseModel):
    bean_name: str
    best_score: float
    avg_score: float
    best_params: dict
    sessions: List[BrewCompareItem]


# ------------------ Social ------------------
class PostBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: Optional[str] = None
    brew_id: Optional[int] = None
    is_public: bool = True


class PostCreate(PostBase):
    pass


class PostOut(PostBase):
    id: int
    user_id: int
    created_at: datetime
    username: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)
