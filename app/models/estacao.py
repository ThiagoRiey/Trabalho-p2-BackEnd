from sqlalchemy import String, Boolean, Numeric, JSON
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal

from app.core.database import Base

class Estacao(Base):
    __tablename__ = "estacoes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    identificador: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    tipo_hardware: Mapped[str] = mapped_column(String(50), nullable=False) # Ex: PC, PS5
    status: Mapped[str] = mapped_column(String(20), default="LIVRE", nullable=False) 
    preco_hora: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    especificacoes: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ativo: Mapped[bool] = mapped_column(default=True, nullable=False)