from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

# 1. Base com os nomes exatos do seu banco
class JogoBase(BaseModel):
    titulo: str
    plataforma: str
    tipo_operacao: str # APENAS_VENDA, APENAS_ALUGUEL, AMBOS
    estoque_total: int = 0
    estoque_disponivel: int = 0
    preco_venda: Optional[Decimal] = None
    preco_aluguel_dia: Optional[Decimal] = None
    ativo: bool = True

# 2. Schema de Criação
class JogoCreate(JogoBase):
    pass

# 3. Schema de Resposta
class JogoResponse(JogoBase):
    id: int

    class Config:
        from_attributes = True