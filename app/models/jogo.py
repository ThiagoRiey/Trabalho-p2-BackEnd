from sqlalchemy import String, Boolean, Numeric, Integer, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal

from app.core.database import Base 

class Jogo(Base):
    __tablename__ = "jogos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    plataforma: Mapped[str] = mapped_column(String(50), nullable=False)
    tipo_operacao: Mapped[str] = mapped_column(String(50), nullable=False) # Ex: APENAS_VENDA, APENAS_ALUGUEL, AMBOS
    estoque_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estoque_disponivel: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    preco_venda: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    preco_aluguel_dia: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    ativo: Mapped[bool] = mapped_column(default=True, nullable=False)

    multa_atraso_dia: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    
    ativo: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Constraints no banco para garantir que o estoque nunca fique negativo
    __table_args__ = (
        CheckConstraint('estoque_total >= 0', name='check_estoque_total_positivo'),
        CheckConstraint('estoque_disponivel >= 0', name='check_estoque_disponivel_positivo'),
    )