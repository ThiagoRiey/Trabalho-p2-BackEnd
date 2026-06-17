from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal

# 1. Base: O que é preciso para abrir a sessão
class SessaoLanBase(BaseModel):
    usuario_id: int
    estacao_id: int

class SessaoLanCreate(SessaoLanBase):
    pass

# 2. Resposta: Devolvemos tudo, incluindo o que o banco gerou automaticamente
class SessaoLanResponse(SessaoLanBase):
    id: int
    status: str
    inicio: datetime
    fim: Optional[datetime] = None
    valor_total: Optional[Decimal] = None

    class Config:
        from_attributes = True