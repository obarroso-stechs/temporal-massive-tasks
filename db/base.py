"""Database infrastructure: async engine, sessions and @atomic decorator."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from configurations.database import DATABASE_URL

logger = logging.getLogger(__name__)

# ── Engine ────────────────────────────────────────────────────────────────────

_async_engine = create_async_engine(DATABASE_URL, echo=False)

# ── Session factory ───────────────────────────────────────────────────────────

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=_async_engine,
    expire_on_commit=False,
    autoflush=False,
)


# ── ORM Base ──────────────────────────────────────────────────────────────────

class Base(DeclarativeBase):
    pass


def async_atomic(function: Callable[..., Awaitable[Any]]):
    """Wrap an async repository method with transaction semantics.

    Expected argument: an AsyncSession provided as `db` kwarg or positional arg.
    If there is no active transaction, this decorator opens one and ensures
    commit/rollback semantics. If there is an outer transaction, it defers
    commit/rollback to that owner.
    """

    @wraps(function)
    async def wrapper(*args, **kwargs):
        db = kwargs.get("db")
        if db is None:
            for arg in args:
                if isinstance(arg, AsyncSession):
                    db = arg
                    break

        if db is None:
            raise ValueError(f"{function.__name__} requires an AsyncSession argument named 'db'")

        try:
            if db.in_transaction():
                return await function(*args, **kwargs)

            async with db.begin():
                return await function(*args, **kwargs)
        except Exception as e:
            logger.exception("Rollback transaction because of exception %s", e)
            raise

    return wrapper
