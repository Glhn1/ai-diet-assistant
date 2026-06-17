from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func

from ..database import Base


class Profile(Base):
    """Kullanıcının profil, sağlık ve tercih bilgilerini saklar"""
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, unique=True)

    age = Column(Integer)
    weight = Column(Float)
    height = Column(Float)

    goal = Column(String)
    diet_type = Column(String)
    allergies = Column(Text)

    bmi = Column(Float)
    bmi_status = Column(String)

    current_calories = Column(Integer, default=0)
    current_water = Column(Float, default=0.0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Analysis(Base):
    """Yüklenen görsel analizlerini saklar"""
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)

    image_path = Column(String)
    ingredients = Column(Text)
    recipe = Column(Text)
    nutrition = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MealPlan(Base):
    """Kullanıcıya özel oluşturulan haftalık diyet planlarını saklar"""
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)

    plan_data = Column(Text)

    ingredients_snapshot = Column(Text)
    profile_snapshot = Column(Text)
    input_hash = Column(String, index=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SavedRecipe(Base):
    """Kullanıcının oluşturduğu tarifleri saklar"""
    __tablename__ = "saved_recipes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)

    title = Column(String)
    kcal = Column(String)
    tag = Column(String)
    ingredients = Column(Text)
    recipe_text = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ShoppingListRecord(Base):
    """Kullanıcıya ait oluşturulan alışveriş listelerini saklar"""
    __tablename__ = "shopping_lists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)

    list_data = Column(Text)
    ingredients_snapshot = Column(Text)
    diet_plan_snapshot = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())