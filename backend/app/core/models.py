"""Database schema (MySQL / MariaDB)."""
from datetime import date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, Double, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.mysql import VARCHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


# MySQL's default text comparison treats e and é as equal; emails must match exactly
Email = String(160).with_variant(VARCHAR(160, charset="utf8mb4", collation="utf8mb4_bin"), "mysql")


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(Email, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    token_version: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    profile: Mapped["Profile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    sex: Mapped[str | None] = mapped_column(String(10))
    age: Mapped[int | None] = mapped_column(Integer)
    height_cm: Mapped[float | None] = mapped_column(Double)
    weight_kg: Mapped[float | None] = mapped_column(Double)
    activity: Mapped[str] = mapped_column(String(20), default="moderate")
    goal: Mapped[str] = mapped_column(String(30), default="balanced")
    diet: Mapped[str] = mapped_column(String(20), default="none")
    avoid_tags: Mapped[list] = mapped_column(JSON, default=list)      # allergens, e.g. ["nuts"]
    disliked_foods: Mapped[list] = mapped_column(JSON, default=list)  # food ids
    user: Mapped[User] = relationship(back_populates="profile")


class Nutrient(Base):
    __tablename__ = "nutrients"
    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(60))
    unit: Mapped[str] = mapped_column(String(8))
    daily_value: Mapped[float | None] = mapped_column(Double)


class Food(Base):
    __tablename__ = "foods"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    usda_ndb: Mapped[str] = mapped_column(String(8))
    name: Mapped[str] = mapped_column(String(80))
    usda_name: Mapped[str] = mapped_column(String(200))
    food_group: Mapped[str] = mapped_column(String(20), index=True)
    serving_g: Mapped[float] = mapped_column(Double)
    serving_label: Mapped[str] = mapped_column(String(80))
    nutrients: Mapped[list["FoodNutrient"]] = relationship(cascade="all, delete-orphan")


class FoodNutrient(Base):
    __tablename__ = "food_nutrients"
    food_id: Mapped[str] = mapped_column(ForeignKey("foods.id", ondelete="CASCADE"), primary_key=True)
    nutrient_id: Mapped[str] = mapped_column(ForeignKey("nutrients.id"), primary_key=True)
    amount_per_100g: Mapped[float] = mapped_column(Double)


class PantryItem(Base):
    """Foods the user says are available at home."""
    __tablename__ = "pantry_items"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    food_id: Mapped[str] = mapped_column(ForeignKey("foods.id"), primary_key=True)


class Meal(Base):
    """A meal the user has CONFIRMED eating. Planned meals live in plan_meals."""
    __tablename__ = "meals"
    __table_args__ = (Index("ix_meals_user_day", "user_id", "day"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    day: Mapped[date] = mapped_column(Date)
    meal_type: Mapped[str] = mapped_column(String(12))
    source: Mapped[str] = mapped_column(String(12), default="manual")  # manual | chat | plan
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    items: Mapped[list["MealItem"]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class MealItem(Base):
    __tablename__ = "meal_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    meal_id: Mapped[int] = mapped_column(ForeignKey("meals.id", ondelete="CASCADE"), index=True)
    food_id: Mapped[str] = mapped_column(ForeignKey("foods.id"))
    grams: Mapped[float] = mapped_column(Double)
    estimated: Mapped[bool] = mapped_column(Boolean, default=False)  # amount was assumed, not stated
    certainty: Mapped[float] = mapped_column(Double, default=1.0)


class Plan(Base):
    __tablename__ = "plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    day: Mapped[date] = mapped_column(Date)
    goal: Mapped[str] = mapped_column(String(30))
    trace: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    meals: Mapped[list["PlanMeal"]] = relationship(cascade="all, delete-orphan", lazy="selectin", order_by="PlanMeal.id")


class PlanMeal(Base):
    __tablename__ = "plan_meals"
    __table_args__ = (UniqueConstraint("plan_id", "meal_type"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id", ondelete="CASCADE"), index=True)
    meal_type: Mapped[str] = mapped_column(String(12))
    status: Mapped[str] = mapped_column(String(12), default="planned")  # planned | eaten | skipped
    meal_id: Mapped[int | None] = mapped_column(ForeignKey("meals.id", ondelete="SET NULL"))
    items: Mapped[list] = mapped_column(JSON, default=list)  # [{food_id, grams}]


class Conversation(Base):
    """One saved chat. state keeps what the assistant waits for and the last topic, so a chat can be continued later."""
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(80))
    state: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    conversation_id: Mapped[int | None] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(10))
    text: Mapped[str] = mapped_column(Text)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
