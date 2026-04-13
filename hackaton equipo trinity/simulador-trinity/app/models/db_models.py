from datetime import datetime
from sqlalchemy import Boolean, Column, Integer, String, TIMESTAMP, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base


class UsuarioDB(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    nombre = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relaciones
    simulaciones = relationship("SimulacionDB", back_populates="usuario", cascade="all, delete-orphan")
    alertas = relationship("AlertaDB", back_populates="usuario", cascade="all, delete-orphan")
