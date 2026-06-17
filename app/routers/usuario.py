from typing import List
from app.models import usuario
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioResponse

# Criamos o "roteador" para organizar os links da API
router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.post("/", response_model=UsuarioResponse)
def criar_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    # 1. Verifica se o e-mail já está cadastrado no banco
    db_usuario = db.query(Usuario).filter(Usuario.email == usuario.email).first()
    if db_usuario:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")
    
    # 2. Prepara o novo usuário (Em um sistema real em produção, faríamos o hash da senha aqui)
    novo_usuario = Usuario(
        nome=usuario.nome,
        email=usuario.email,
        cpf=usuario.cpf,
        telefone=usuario.telefone, # <-- INCLUÍMOS O TELEFONE AQUI
        senha=usuario.senha,
        is_admin=usuario.is_admin
    )
    
    # 3. Salva no banco de dados
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)
    
    # 4. Devolve os dados (o Schema UsuarioResponse vai esconder a senha automaticamente!)
    return novo_usuario

@router.get("/", response_model=List[UsuarioResponse])
def listar_usuarios(db: Session = Depends(get_db)):
    # O comando .all() vai no banco e traz todas as linhas da tabela de uma vez
    usuarios = db.query(Usuario).all()
    return usuarios