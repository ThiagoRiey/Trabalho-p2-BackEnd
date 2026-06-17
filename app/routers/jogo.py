from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.jogo import Jogo
from app.schemas.jogo import JogoCreate, JogoResponse

router = APIRouter(prefix="/jogo", tags=["Jogo"])

@router.post("/", response_model=JogoResponse)
def criar_jogo(jogo: JogoCreate, db: Session = Depends(get_db)):
    # Evita títulos duplicados no banco
    db_jogo = db.query(Jogo).filter(Jogo.titulo == jogo.titulo).first()
    if db_jogo:
        raise HTTPException(status_code=400, detail="Este jogo já está cadastrado no catálogo.")
    
    # Prepara o jogo para o banco
    novo_jogo = Jogo(
        titulo=jogo.titulo,
        plataforma=jogo.plataforma,
        tipo_operacao=jogo.tipo_operacao,
        estoque_total=jogo.estoque_total,
        estoque_disponivel=jogo.estoque_disponivel,
        preco_venda=jogo.preco_venda,
        preco_aluguel_dia=jogo.preco_aluguel_dia,
        ativo=jogo.ativo
    )
    
    db.add(novo_jogo)
    db.commit()
    db.refresh(novo_jogo)
    
    return novo_jogo

@router.get("/", response_model=List[JogoResponse])
def listar_jogos(db: Session = Depends(get_db)):
    return db.query(Jogo).all()