from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text
from database import Base


class Dessert(Base):
    __tablename__ = "desserts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    category = Column(String(60), nullable=False, default="Выпечка")
    prep_minutes = Column(Integer, nullable=False)
    difficulty = Column(String(30), nullable=False, default="Средняя")
    status = Column(String(40), nullable=False, default="В планах")
    notes = Column(Text, nullable=True, default="")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
