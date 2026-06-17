from sqlalchemy.orm import Session
from datetime import datetime, timezone
from decimal import Decimal

from app.core.exceptions import DomainException
from app.models.sessao_lan import SessaoLan
from app.models.estacao import Estacao
from app.models.usuario import Usuario
from app.repositories.sessao_lan import SessaoLanRepository
from app.schemas.sessao_lan import SessaoLanCreate

class SessaoLanService:
    def __init__(self, db: Session):
        self.db = db
        self.sessao_repo = SessaoLanRepository(db)

    def abrir_sessao(self, dados: SessaoLanCreate):
        # 1. Verifica se o usuário existe
        usuario = self.db.query(Usuario).filter(Usuario.id == dados.usuario_id).first()
        if not usuario:
            raise DomainException(error_code="USER_NOT_FOUND", message="Usuário não encontrado.", status_code=404)

        # 2. Verifica se a estação existe e está livre (Regra RN-001)
        estacao = self.db.query(Estacao).filter(Estacao.id == dados.estacao_id).first()
        if not estacao:
            raise DomainException(error_code="STATION_NOT_FOUND", message="Estação não encontrada.", status_code=404)
        
        if estacao.status != "LIVRE":
            raise DomainException(
                error_code="STATION_UNAVAILABLE",
                message="Esta estação não está livre no momento.",
                status_code=400,
                details={"estacao_id": dados.estacao_id, "status_atual": estacao.status}
            )

        # 3. Cria a sessão e bloqueia a máquina
        nova_sessao = SessaoLan(
            usuario_id=dados.usuario_id,
            estacao_id=dados.estacao_id
        )
        estacao.status = "OCUPADA"
        
        # 4. Manda o repositório salvar
        return self.sessao_repo.salvar_nova(nova_sessao)

    def finalizar_sessao(self, sessao_id: int):
        # 1. Pede pro repositório buscar a sessão
        sessao = self.sessao_repo.buscar_por_id(sessao_id)
        if not sessao:
            raise DomainException(error_code="SESSION_NOT_FOUND", message="Sessão não encontrada.", status_code=404)
            
        # 2. Regra de Negócio: Estado Terminal (Regra RN-002)
        if sessao.status == "FINALIZADA":
            raise DomainException(
                error_code="SESSION_ALREADY_CLOSED",
                message="Esta sessão já foi finalizada e é um estado terminal.",
                status_code=400,
                details={"sessao_id": sessao_id}
            )

        # 3. Busca a estação para pegar o preço e liberar depois
        estacao = self.db.query(Estacao).filter(Estacao.id == sessao.estacao_id).first()

        # 4. A Matemática Financeira
        sessao.fim = datetime.now(timezone.utc)
        sessao.status = "FINALIZADA"
        
        tempo_jogado = sessao.fim - sessao.inicio
        horas_jogadas = Decimal(tempo_jogado.total_seconds() / 3600)
        sessao.valor_total = round(horas_jogadas * estacao.preco_hora, 2)

        # 5. Libera a máquina
        if estacao:
            estacao.status = "LIVRE"

        # 6. Manda o repositório atualizar o banco
        self.sessao_repo.atualizar()
        return sessao

    def listar_todas(self):
        return self.sessao_repo.listar_todas()