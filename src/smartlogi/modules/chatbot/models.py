from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from smartlogi.infrastructure.database import Base


class chat:
    __tablename__ = 'chats'
    id = Column(Integer, primary_key=True)
