from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.estacao import Estacao
from app.schemas.estacao import EstacaoCreate, EstacaoResponse

router = APIRouter(prefix="/estacoes", tags=["Estações"])

@router.post("/", response_model=EstacaoResponse)
def criar_estacao(estacao: EstacaoCreate, db: Session = Depends(get_db)):
    # 1. Verifica se o identificador (ex: PC-01) já existe no banco
    db_estacao = db.query(Estacao).filter(Estacao.identificador == estacao.identificador).first()
    if db_estacao:
        raise HTTPException(status_code=400, detail="Uma estação com este identificador já existe.")
    
    # 2. Prepara a nova máquina com os dados validados pelo Pydantic
    nova_estacao = Estacao(
        identificador=estacao.identificador,
        tipo_hardware=estacao.tipo_hardware,
        status=estacao.status,
        preco_hora=estacao.preco_hora,
        especificacoes=estacao.especificacoes,
        ativo=estacao.ativo
    )
    
    # 3. Grava no PostgreSQL
    db.add(nova_estacao)
    db.commit()
    db.refresh(nova_estacao)
    
    return nova_estacao

@router.get("/", response_model=List[EstacaoResponse])
def listar_estacoes(db: Session = Depends(get_db)):
    # Retorna todas as máquinas cadastradas
    return db.query(Estacao).all()