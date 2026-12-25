#one-to-many relationship between user and expenses
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base

class User(Base):
    __tablename__="users"

    id=Column(Integer, primary_key=True, index=True)
    name=Column(String, nullable=False)
    email=Column(String, unique=True, index=True, nullable=False)
    hashed_password=Column(String, nullable=False)

    expenses=relationship("Expense", back_populates="owner")

class Expense(Base):
    __tablename__="expenses"

    id=Column(Integer, primary_key=True, index=True)
    title=Column(String, nullable=False)
    amount=Column(Float, nullable=False)
    category=Column(String, nullable=False)
    created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user_id=Column(Integer, ForeignKey("users.id"))
    owner=relationship("User", back_populates="expenses")