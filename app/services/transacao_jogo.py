from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.core.exceptions import DomainException
from app.models.transacao_jogo import TransacaoJogo
from app.models.jogo import Jogo
from app.models.usuario import Usuario
from app.repositories.transacao_jogo import TransacaoJogoRepository
from app.schemas.transacao_jogo import TransacaoJogoCreate

class TransacaoJogoService:
    def __init__(self, db: Session):
        self.db = db
        self.transacao_repo = TransacaoJogoRepository(db)

    def criar_transacao(self, transacao: TransacaoJogoCreate):
        # 1. Verifica se Usuário e Jogo existem
        usuario = self.db.query(Usuario).filter(Usuario.id == transacao.usuario_id).first()
        if not usuario:
            raise DomainException(error_code="USER_NOT_FOUND", message="Usuário não encontrado.", status_code=404)

        jogo = self.db.query(Jogo).filter(Jogo.id == transacao.jogo_id).first()
        if not jogo:
            raise DomainException(error_code="GAME_NOT_FOUND", message="Jogo não encontrado no catálogo.", status_code=404)

        # 2. Trava de segurança para estoque
        if jogo.estoque_disponivel <= 0:
            raise DomainException(
                error_code="INSUFFICIENT_STOCK",
                message="O jogo está fora de estoque no momento.",
                status_code=400,
                details={"jogo_id": jogo.id, "titulo": jogo.titulo}
            )

        # 3. Monta a base da transação
        nova_transacao = TransacaoJogo(
            usuario_id=transacao.usuario_id,
            jogo_id=transacao.jogo_id,
            tipo_transacao=transacao.tipo_transacao.upper()
        )

        # 4. Regras de Negócio: VENDA vs ALUGUEL
        if nova_transacao.tipo_transacao == "VENDA":
            if jogo.preco_venda is None:
                raise DomainException(
                    error_code="INVALID_OPERATION",
                    message="Este jogo não está disponível para venda.",
                    status_code=400,
                    details={"jogo_id": jogo.id, "tipo_operacao_permitida": jogo.tipo_operacao}
                )
            
            nova_transacao.status = "CONCLUIDO"
            nova_transacao.valor_base = jogo.preco_venda
            nova_transacao.valor_total = jogo.preco_venda
            
            jogo.estoque_total -= 1
            jogo.estoque_disponivel -= 1

        elif nova_transacao.tipo_transacao == "ALUGUEL":
            if jogo.preco_aluguel_dia is None or transacao.dias_aluguel is None:
                raise DomainException(
                    error_code="MISSING_RENTAL_INFO",
                    message="Preço de aluguel não definido ou quantidade de dias não informada.",
                    status_code=400
                )
            
            nova_transacao.status = "PENDENTE"
            nova_transacao.valor_base = jogo.preco_aluguel_dia * Decimal(transacao.dias_aluguel)
            nova_transacao.valor_total = nova_transacao.valor_base
            nova_transacao.data_devolucao_prevista = datetime.now(timezone.utc) + timedelta(days=transacao.dias_aluguel)
            
            jogo.estoque_disponivel -= 1
            
        else:
            raise DomainException(
                error_code="INVALID_TRANSACTION_TYPE",
                message="Tipo de transação inválido. Use VENDA ou ALUGUEL.",
                status_code=400,
                details={"tipo_informado": nova_transacao.tipo_transacao}
            )

        # 5. Salva tudo usando o repositório
        return self.transacao_repo.salvar_nova(nova_transacao)

    def listar_todas(self, skip: int = 0, limit: int = 10, tipo: str = None):
        return self.transacao_repo.listar_todas(skip=skip, limit=limit, tipo=tipo)