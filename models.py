import asyncio
import uuid

import datetime as _dt
from typing import List, Iterable, Tuple
from sqlalchemy import (
    Integer, String, func, DateTime, ForeignKey, select,
    Boolean, Float, and_, delete, or_, update,
    CheckConstraint, distinct, UniqueConstraint, BLOB
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import relationship, selectinload, Mapped, mapped_column
from database import engine, Base, connection, SessionLocal
from datetime import datetime, timedelta


class User(Base):

    phone_number: Mapped[str] = mapped_column(unique=True)
    mail: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    public_id: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str]
    balance: Mapped[float] = mapped_column(default=0.0)
    #address: Mapped[str]
    admin: Mapped[bool] = mapped_column(default=False)



class Organization(Base):
    name: Mapped[str]
    address: Mapped[str] = mapped_column(unique=True)
    public_id: Mapped[str] = mapped_column(unique=True)
    manager_phone: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column(nullable=True)
    username: Mapped[str] = mapped_column(unique=True, nullable=True)
    balance: Mapped[float] = mapped_column(default = 0.0)
    ico_url: Mapped[str]
    verified: Mapped[bool] = mapped_column(default=False)
    #available_items: Mapped[list["AvailableItem"]] = relationship("AvailableItem", back_populates="organization",  cascade="all, delete-orphan")
    slots: Mapped[list["Slot"]] = relationship("Slot", back_populates="organization",  cascade="all, delete-orphan")


class Slot(Base):
    address: Mapped[str] = mapped_column(unique=True)
    public_id: Mapped[str] = mapped_column(unique=True)
    description: Mapped[str]
    organization_id: Mapped[str] = mapped_column(ForeignKey('organizations.public_id'))
    organization: Mapped[str] = relationship("Organization", back_populates="slots")
    items: Mapped[list["SlotsItem"]] = relationship("SlotsItem", back_populates="slot", cascade="all, delete-orphan")


class SlotsItem(Base):
    __tablename__ = "slots_items"
    name: Mapped[str]
    public_id: Mapped[str] = mapped_column(unique=True)
    filepath: Mapped[str]
    slot_id: Mapped[str] = mapped_column(ForeignKey('slots.public_id'))
    available_amount: Mapped[int]
    price: Mapped[float]
    expire: Mapped[datetime]
    slot: Mapped["Slot"] = relationship("Slot", back_populates="items")
    users_items: Mapped["UsersItem"] = relationship(
        "UsersItem",
        cascade="all, delete-orphan",
    )



class UsersItem(Base):
    __tablename__ = "users_items"
    user_id: Mapped[str] = mapped_column(ForeignKey('users.public_id'))
    slot_item_id: Mapped[str] = mapped_column(ForeignKey('slots_items.public_id'))
    amount: Mapped[int]
    item: Mapped["SlotsItem"] = relationship("SlotsItem",
                                             uselist=False, viewonly=True)


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


if __name__ == "__main__":
    asyncio.run(create_tables())
