#from pydantic import BaseModel, EmailStr
from pydantic import BaseModel
from datetime import datetime

# 1. Base: O que é comum para qualquer situação
class UsuarioBase(BaseModel):
    nome: str
    email: str
    cpf: str
    telefone: str  # <-- AGORA O USUÁRIO É OBRIGADO A MANDAR O TELEFONE
    is_admin: bool = False

# 2. Create: Usado apenas quando o usuário preenche o formulário para se cadastrar
class UsuarioCreate(UsuarioBase):
    senha: str

# 3. Response: Usado para devolver os dados na tela (esconde a senha e mostra o ID gerado)
class UsuarioResponse(UsuarioBase):
    id: int
    saldo_horas: int
    ativo: bool
    criado_em: datetime

    # Esta configuração avisa ao Pydantic para ler os dados do SQLAlchemy sem dar erro
    class Config:
        from_attributes = True