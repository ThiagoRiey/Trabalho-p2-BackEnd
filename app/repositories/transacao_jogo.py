from sqlalchemy.orm import Session
from app.models.transacao_jogo import TransacaoJogo

class TransacaoJogoRepository:
    def __init__(self, db: Session):
        self.db = db

    def listar_todas(self, skip: int = 0, limit: int = 10, tipo: str = None):
        """Retorna as transações com paginação e filtro opcional por tipo."""
        query = self.db.query(TransacaoJogo)
        
        # Se o usuário passou um filtro (ex: "VENDA" ou "ALUGUEL"), aplicamos na busca
        if tipo:
            query = query.filter(TransacaoJogo.tipo_transacao == tipo.upper())
            
        # Aplica a paginação (offset = pular registros, limit = quantidade máxima)
        return query.offset(skip).limit(limit).all()

    def salvar_nova(self, nova_transacao: TransacaoJogo):
        """Salva uma nova transação no banco e confirma a transação."""
        self.db.add(nova_transacao)
        self.db.commit()
        self.db.refresh(nova_transacao)
        return nova_transacao