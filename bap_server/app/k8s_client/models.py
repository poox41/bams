
from sqlalchemy import Boolean, Column, Integer, String, JSON
from app.models.base import Base


class Port(Base):
    __tablename__ = "port"
    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)
