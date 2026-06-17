from fastapi.testclient import TestClient
from app.main import app

# O TestClient simula um navegador/Swagger acessando a nossa API
client = TestClient(app)

def test_1_health_check_deve_retornar_online():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_2_listar_transacoes_deve_funcionar():
    response = client.get("/transacoes/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_3_listar_sessoes_deve_funcionar():
    response = client.get("/sessoes/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_4_transacao_com_tipo_invalido_deve_falhar():
    # Mandando um tipo "EMPRESTIMO" que não existe
    payload = {
        "usuario_id": 1,
        "jogo_id": 1,
        "tipo_transacao": "EMPRESTIMO"
    }
    response = client.post("/transacoes/", json=payload)
    assert response.status_code == 422
    assert "O tipo de transação deve ser estritamente VENDA ou ALUGUEL" in response.text

def test_5_aluguel_com_dias_negativos_deve_falhar():
    # Mandando dias_aluguel = -5
    payload = {
        "usuario_id": 1,
        "jogo_id": 1,
        "tipo_transacao": "ALUGUEL",
        "dias_aluguel": -5
    }
    response = client.post("/transacoes/", json=payload)
    assert response.status_code == 422
    assert "maior que zero" in response.text

def test_6_buscar_transacoes_com_filtro_venda():
    # Testa o nosso sistema de filtros e paginação
    response = client.get("/transacoes/?tipo=VENDA")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_7_finalizar_sessao_inexistente_deve_falhar():
    # Tenta finalizar uma sessão com um ID absurdo
    response = client.post("/sessoes/99999/finalizar")
    assert response.status_code == 404
    assert response.json()["error"] == "SESSION_NOT_FOUND"

def test_8_criar_transacao_usuario_inexistente_deve_falhar():
    # Tenta alugar um jogo para um usuário fantasma
    payload = {
        "usuario_id": 99999,
        "jogo_id": 1,
        "tipo_transacao": "VENDA"
    }
    response = client.post("/transacoes/", json=payload)
    assert response.status_code == 404
    assert response.json()["error"] == "USER_NOT_FOUND"

def test_9_verificar_documentacao_swagger_online():
    # Garante que a documentação visual da API está funcionando
    response = client.get("/docs")
    assert response.status_code == 200

def test_10_verificar_esquema_openapi():
    # Garante que o arquivo de configuração estrutural do FastAPI está integro
    response = client.get("/openapi.json")
    assert response.status_code == 200