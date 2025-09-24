import asyncio
import os
from datetime import datetime

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_session, create_async_engine, async_scoped_session, async_sessionmaker, \
    AsyncSession, AsyncAttrs
from sqlalchemy.orm import declarative_base, DeclarativeBase, Mapped, mapped_column, declared_attr
from sqlalchemy import URL, Integer, func, NullPool
from dotenv import load_dotenv

load_dotenv()

db = os.getenv("DATABASE")
host = os.getenv("HOST")
#port = os.getenv("PORT")
username = os.getenv("USERNAME_PG")
password = os.getenv("PASSWORD")
drivername = os.getenv("DRIVERNAME", "postgresql+asyncpg")

url = URL.create(
    database=db,
    host=host,
    port=5432,
    username=username,
    password=password,
    drivername=drivername,

)

print(url)

engine = create_async_engine(
    url,
    pool_size=int(os.getenv("POOL_SIZE", 60)),
    max_overflow=int(os.getenv("MAX_OVERFLOW", 10)),
    pool_timeout=int(os.getenv("POOL_TIMEOUT", 20)),
    pool_recycle=int(os.getenv("POOL_RECYCLE", 1800)),
    pool_pre_ping=True,
    echo=False,
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

class Base(AsyncAttrs, DeclarativeBase):
    __abstract__ = True
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    @declared_attr.directive
    def __tablename__(cls) -> str:

        return cls.__name__.lower() + 's'

async def get_session() -> AsyncSession:
    session = SessionLocal()
    try:
        yield session
    except SQLAlchemyError:
        await session.rollback()
        raise
    finally:
        await session.close()
        await engine.dispose()

def connection(method):
    """
    Оборачивает DAO-методы, гарантируя наличие AsyncSession.

    Алгоритм:
    1. Если вызывающий уже передал ``session``            → просто вызываем метод.
    2. Иначе открываем свою сессию через ``SessionLocal`` → передаём методy.
       * При исключении делаем rollback.
       * В любом случае корректно закрываем сессию.
    """

    async def wrapper(*args, **kwargs):
        # ── 1. Сессия уже передана внешним кодом ────────────────────────────────
        if "session" in kwargs and isinstance(kwargs["session"], AsyncSession):
            return await method(*args, **kwargs)

        # ── 2. Сессии нет → создаём свою ────────────────────────────────────────
        async with SessionLocal() as session:
            # Поддерживаем совместимость со старыми участками кода,
            # где ожидалась явная установка цикла событий.
            loop = asyncio.get_event_loop()
            asyncio.set_event_loop(loop)
            await asyncio.sleep(0.02)  # микропаузa для распределённой нагрузки

            try:
                # ВАЖНО: не открываем транзакцию вручную — SQLAlchemy сделает сам
                return await method(*args, session=session, **kwargs)
            except Exception as exc:
                await session.rollback()   # откат изменений
                print(exc)                 # логируем ошибку
                raise                       # пробрасываем дальше
            finally:
                await session.close()      # закрываем собственную сессию
                await engine.dispose()

    return wrapper
