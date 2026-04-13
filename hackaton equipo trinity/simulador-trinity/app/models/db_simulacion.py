from datetime import datetime
from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base


class SimulacionDB(Base):
    __tablename__ = "simulaciones"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    perfil_id = Column(Integer, ForeignKey("perfiles_inversion.id"), nullable=False)
    edad = Column(Integer, nullable=False)
    horizonte = Column(Integer, nullable=False)
    tipo_aporte = Column(SQLEnum('mensual', 'unico', name='tipo_aporte_enum'), nullable=False)
    monto_aporte = Column(DECIMAL(15, 2), nullable=False)
    incremento_anual_aporte = Column(DECIMAL(5, 2), default=0)
    capital_proyectado = Column(DECIMAL(15, 2))
    total_aportado = Column(DECIMAL(15, 2))
    rendimiento_estimado = Column(DECIMAL(15, 2))
    version_modelo = Column(String(50))
    created_at = Column(TIMESTAMP, default=datetime.utcnow, index=True)

    # Relaciones
    usuario = relationship("UsuarioDB", back_populates="simulaciones")
    perfil = relationship("PerfilInversionDB", back_populates="simulaciones")
    proyecciones = relationship("ProyeccionAnualDB", back_populates="simulacion", cascade="all, delete-orphan")


class ProyeccionAnualDB(Base):
    __tablename__ = "proyecciones_anuales"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    simulacion_id = Column(Integer, ForeignKey("simulaciones.id", ondelete="CASCADE"), nullable=False, index=True)
    anio = Column(Integer, nullable=False)
    edad = Column(Integer, nullable=False)
    aporte_anual = Column(DECIMAL(15, 2), nullable=False)
    saldo_estimado = Column(DECIMAL(15, 2), nullable=False)

    # Relaciones
    simulacion = relationship("SimulacionDB", back_populates="proyecciones")
