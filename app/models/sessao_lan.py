from datetime import datetime
from decimal import Decimal
from sqlalchemy import ForeignKey, String, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base

class SessaoLan(Base):
    __tablename__ = 'sessao_lan'


    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # chaves Estrangeiras conectando com as tabelas Usuario e Estação
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuarios.id'), nullable=False)
    estacao_id: Mapped[int] = mapped_column(ForeignKey('estacoes.id'), nullable=False)  

    # Controle de Estado da Regra de Negócio
    status: Mapped[str] = mapped_column(String(20), default="RESERVADA", nullable=False)

    #Controle de tempo
    inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    fim: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Cálculo Derivado (só é preenchido quando a sessão finaliza)
    valor_total: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)