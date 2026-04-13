from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP
from sqlalchemy.orm import relationship
from app.database import Base


class PerfilInversionDB(Base):
    __tablename__ = "perfiles_inversion"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), unique=True, nullable=False)
    descripcion = Column(Text)
    rentabilidad_esperada = Column(DECIMAL(5, 2))
    volatilidad = Column(DECIMAL(5, 2))
    porcentaje_renta_variable = Column(DECIMAL(5, 2))
    porcentaje_renta_fija = Column(DECIMAL(5, 2))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relaciones
    simulaciones = relationship("SimulacionDB", back_populates="perfil")
