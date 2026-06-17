from sqlalchemy.orm import Session
from app.models.sessao_lan import SessaoLan

class SessaoLanRepository:
    def __init__(self, db: Session):
        self.db = db

    def buscar_por_id(self, sessao_id: int):
        """Busca uma sessão específica no banco de dados pelo ID."""
        return self.db.query(SessaoLan).filter(SessaoLan.id == sessao_id).first()

    def listar_todas(self):
        """Retorna todas as sessões registradas."""
        return self.db.query(SessaoLan).all()

    def salvar_nova(self, nova_sessao: SessaoLan):
        """Salva uma nova sessão no banco de dados."""
        self.db.add(nova_sessao)
        self.db.commit()
        self.db.refresh(nova_sessao)
        return nova_sessao

    def atualizar(self):
        """Aplica as modificações feitas em uma sessão existente."""
        self.db.commit()