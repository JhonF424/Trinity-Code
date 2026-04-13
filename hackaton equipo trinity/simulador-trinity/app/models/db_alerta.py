from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base


class AlertaDB(Base):
    __tablename__ = "alertas"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    tipo = Column(String(100), nullable=False)
    mensaje = Column(Text, nullable=False)
    severidad = Column(SQLEnum('info', 'warning', 'error', name='severidad_enum'), default='info')
    leida = Column(Boolean, default=False, index=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relaciones
    usuario = relationship("UsuarioDB", back_populates="alertas")
