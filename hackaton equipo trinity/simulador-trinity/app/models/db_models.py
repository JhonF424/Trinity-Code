from datetime import datetime
from sqlalchemy import Boolean, Column, Integer, String, TIMESTAMP
from sqlalchemy.orm import relationship
from app.database import Base


class UsuarioDB(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    tipoDocumento = Column("tipoDocumento", String(50), nullable=False, default="")
    numeroDocumento = Column("numeroDocumento", String(20), nullable=False, unique=True, default="")
    nombres = Column(String(255), nullable=False, default="")
    apellidos = Column(String(255), nullable=False, default="")
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    aceptoTerminos = Column("aceptoTerminos", Boolean, nullable=False, default=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Propiedad de conveniencia para obtener nombre completo
    @property
    def nombre(self) -> str:
        return f"{self.nombres} {self.apellidos}".strip()

    # Relaciones
    simulaciones = relationship("SimulacionDB", back_populates="usuario", cascade="all, delete-orphan")
    alertas = relationship("AlertaDB", back_populates="usuario", cascade="all, delete-orphan")
