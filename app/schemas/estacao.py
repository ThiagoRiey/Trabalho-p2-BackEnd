from pydantic import BaseModel
from typing import Optional, Dict, Any
from decimal import Decimal

# 1. O que é comum para todas as estações (nomes EXATOS do banco)
class EstacaoBase(BaseModel):
    identificador: str                        # Ex: "PC-01", "PS5-Mesa2"
    tipo_hardware: str                        # Ex: "PC", "PS5", "Xbox"
    status: str = "LIVRE"                     # Status padrão em maiúsculo como no banco
    preco_hora: Decimal                       # Usando Decimal para dinheiro
    especificacoes: Optional[Dict[str, Any]] = None # Dicionário para guardar dados extras
    ativo: bool = True

# 2. Dados para criar
class EstacaoCreate(EstacaoBase):
    pass 

# 3. Como os dados voltam para o usuário
class EstacaoResponse(EstacaoBase):
    id: int

    class Config:
        from_attributes = True