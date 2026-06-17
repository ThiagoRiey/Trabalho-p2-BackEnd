from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from typing import List, Optional

from app.schemas.transacao_jogo import TransacaoJogoCreate, TransacaoJogoResponse
from app.services.transacao_jogo import TransacaoJogoService # <-- Importamos o Service

router = APIRouter(prefix="/transacoes", tags=["Transações de Jogos"])

@router.post("/", response_model=TransacaoJogoResponse)
def criar_transacao(transacao: TransacaoJogoCreate, db: Session = Depends(get_db)):
    servico = TransacaoJogoService(db)
    return servico.criar_transacao(transacao)

@router.get("/", response_model=List[TransacaoJogoResponse])
def listar_transacoes(
    skip: int = 0, 
    limit: int = 10, 
    tipo: Optional[str] = None, 
    db: Session = Depends(get_db)
):
    servico = TransacaoJogoService(db)
    return servico.listar_todas(skip=skip, limit=limit, tipo=tipo)