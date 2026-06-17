from typing import Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, field_validator, model_validator
from typing import Optional

class TransacaoJogoCreate(BaseModel):
    usuario_id: int
    jogo_id: int
    tipo_transacao: str
    dias_aluguel: Optional[int] = None

    # Validador 1: Garante que o tipo é só VENDA ou ALUGUEL
    @field_validator('tipo_transacao')
    @classmethod
    def validar_tipo(cls, v: str):
        tipo = v.upper()
        if tipo not in ['VENDA', 'ALUGUEL']:
            raise ValueError('O tipo de transação deve ser estritamente VENDA ou ALUGUEL.')
        return tipo

    # Validador 2: Garante que aluguéis tenham dias informados e maiores que zero
    @model_validator(mode='after')
    def validar_dias_aluguel(self):
        if self.tipo_transacao == 'ALUGUEL':
            if self.dias_aluguel is None or self.dias_aluguel <= 0:
                raise ValueError('Para transações de ALUGUEL, é obrigatório informar "dias_aluguel" maior que zero.')
        return self

class TransacaoJogoResponse(BaseModel):
    id: int
    usuario_id: int
    jogo_id: int
    tipo_transacao: str
    status: str
    data_transacao: datetime
    data_devolucao_prevista: Optional[datetime] = None
    data_devolucao_real: Optional[datetime] = None
    valor_base: Decimal
    multa_atraso: Decimal
    valor_total: Decimal

    class Config:
        from_attributes = True