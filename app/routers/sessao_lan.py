from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db

from app.schemas.sessao_lan import SessaoLanCreate, SessaoLanResponse
from app.services.sessao_lan import SessaoLanService # <-- Importamos o nosso Chef!

router = APIRouter(prefix="/sessoes", tags=["Sessões da LAN"])

@router.post("/", response_model=SessaoLanResponse)
def abrir_sessao(sessao: SessaoLanCreate, db: Session = Depends(get_db)):
    servico = SessaoLanService(db)
    return servico.abrir_sessao(sessao)

@router.post("/{sessao_id}/finalizar", response_model=SessaoLanResponse)
def finalizar_sessao(sessao_id: int, db: Session = Depends(get_db)):
    servico = SessaoLanService(db)
    return servico.finalizar_sessao(sessao_id)

@router.get("/", response_model=List[SessaoLanResponse])
def listar_sessoes(db: Session = Depends(get_db)):
    servico = SessaoLanService(db)
    return servico.listar_todas()