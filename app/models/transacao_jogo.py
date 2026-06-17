from datetime import datetime
from decimal import Decimal
from sqlalchemy import ForeignKey, String, Numeric, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base

class TransacaoJogo(Base):
    __tablename__ = "transacoes_jogos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # Chaves Estrangeiras conectando Usuário e Jogo
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    jogo_id: Mapped[int] = mapped_column(ForeignKey("jogos.id"), nullable=False)
    
    # ALUGUEL ou VENDA
    tipo_transacao: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # PENDENTE, DEVOLVIDO, ATRASADO, CONCLUIDO
    status: Mapped[str] = mapped_column(String(20), nullable=False) 
    
    data_transacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    
    # Campos específicos para locação (nulos se for venda)
    data_devolucao_prevista: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_devolucao_real: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Cálculos financeiros
    valor_base: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    multa_atraso: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    valor_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

class AuditoriaTransacao(Base):
    __tablename__ = "auditoria_transacoes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    transacao_id: Mapped[int] = mapped_column(Integer, nullable=False)
    acao: Mapped[str] = mapped_column(String(100), nullable=False) # Ex: "CRIACAO_VENDA", "BAIXA_ALUGUEL"
    data_acao: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))