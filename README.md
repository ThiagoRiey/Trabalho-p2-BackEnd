# API de Gestão - LAN House & Jogos

## Descrição do Domínio
Este projeto é uma API RESTful desenvolvida para gerenciar as operações de uma LAN House e Loja de Jogos. O sistema controla o tempo de uso de hardwares (PCs e Consoles) através de sessões, além de gerenciar um catálogo de mídia física de jogos, permitindo transações de venda e locação com controle estrito de estoque e regras de negócio baseadas em estados.

## Como Rodar Localmente
O projeto foi empacotado usando Docker para garantir consistência de infraestrutura. Para iniciar o servidor, o banco de dados PostgreSQL e aplicar as migrações automaticamente, execute um único comando na raiz do projeto:

docker compose up --build

A API estará disponível em: `http://localhost:8000`
A documentação interativa estará em: `http://localhost:8000/docs`

## Diagrama ER 

[Usuario] 1 ------ N [SessaoLan] N ------ 1 [Estacao]
    |
    | 1
    |
    | N
[TransacaoJogo] N ------ 1 [Jogo]

---

# Modelagem de Entidades

1. Usuário ( usuarios)
. Descrição: Representa o cliente cadastrado no sistema da LAN HOUSE.
. Atributos e Constrains: id (PK, int), nome (str, obrigatório), email (str, único, obrigatório), cpf (str, único, obrigatório), ativo (bool, default True).
. Relacionamentos: 1-para-N com SessaoLan e TransacaoJogo (Um usuário pode ter várias sessões e transações).

2. Estação ( estacoes )
. Descrição: Representa os hardwares físicos disponíveis para aluguel (PCs, Consoles).
. Atributos e Constrais: id (PK, int), identificador (str, único, obrigatório), tipo_hardware (str, obrigatório), preco_hora (Decimal, obrigatório).
. Relacionamentos: 1-para-N com SessaoLan.
. Máquina de Estados: LiVRE ↔ OCUPADa. 

3. Jogo ( jogos )
. Descrição: Títulos do catálogo disponíveis para venda ou locação física.
. Atributos e Constrais: id (PK, int), titulo (str, único, obrigatório), estoque_total (int, min 0), estoques_disponivel (int, min 0).
. Relacionamentos: 1-para-N com TransacaoJogo.

4. Sessão LAN (sessao_lan)   
. Descrição: Registro de tempo de uso de uma estação por um usuário.
. Atributos e Constraints: id (PK, int), inicio (datetime, obrigatório), fim (datetime, opcional), valor_total (Decimal, calculado).   
. Relacionamentos: N-para-1 com Usuario e Estacao.   
. Máquina de Estados: RESERVADA → FINALIZADA (Estado Terminal). 

5. Transação de Jogo (transacoes_jogos)
. Descrição: Registro financeiro e logístico de locação ou venda de mídia física.
. Atributos e Constraints: id (PK, int), tipo_transacao (str, obrigatório), data_transacao (datetime), valor_total (Decimal, calculado).   
. Relacionamentos: N-para-1 com Usuario e Jogo.   
. Máquina de Estados: PENDENTE → CONCLUIDO (Estado Terminal para vendas e devoluções). 

---

# Regras de Negócio

Identificador             RN-001
Nome                      Prevenção de sobreposição de sessão
Gatilho                   Ao tentar abrir uma nova Sessão LAN
Pré-condição              A entidade Estacao deve estar obrigatoriamente no estado "LIVRE"
Ação                      Bloquear a criação da sessão para evitar que duas pessoas usem a mesma máquina
Violação                  Erro 400. {"error": "STATION_UNAVAILABLE", "message": "Esta estação não está livre no momento.", "details": {"estacao_id": X}"} 

Identificador             RN-002
Nome                      Transição de estado terminal de Sessão
Gatilho                   Ao tentar finalizar uma Sessão LAN
Pré-condição              O estado atual da sessão deve ser diferente de "FINALIZADA"
Ação                      Rejeitar a requisição, garantindo a imutabilidade do cálculo derivado e da data de fim
Violação                  Erro 400. {"error": "SESSION_ALREADY_CLOSED", "message": "Esta sessão já foi finalizada e é um estado terminal."} 

Identificador             RN-003
Nome                      Prevenção de estoque negativo
Gatilho                   Ao criar uma transação de VENDA ou ALUGUEL
Pré-condição              O atributo estoque_disponivel da entidade Jogo deve ser > 0
Ação                      Bloquear a transação para manter a integridade física e lógica do estoque
Violação                  Erro 400. {"error": "INSUFFICIENT_STOCK", "message": "O jogo está fora de estoque no momento."} 

Identificador             RN-004
Nome                      Restrição de operação do catálogo
Gatilho                   Ao criar uma Transação de VENDA
Pré-condição              O atributo preco_venda da entidade Jogo não pode ser nulo
Ação                      Bloquear a venda de um item que é exclusivo do catálogo de locação
Violação                  Erro 400. {"error": "INVALID_OPERATION", "message": "Este jogo não está disponível para venda."} 

Identificador             RN-005
Nome                      Unicidade no Catálogo de Jogos
Gatilho                   Ao cadastrar um novo Jogo
Pré-condição              Não deve existir nenhum registro prévio com o mesmo titulo
Ação                      Rejeitar o cadastro para evitar inconsistências nas buscas e redundância no controle de estoque
Violação                  Erro 409. {"error": "DUPLICATE_GAME_TITLE", "message": "Já existe um jogo cadastrado com este título no sistema."} 

---

## Cenários de Borda Tratados e Decisões de Design

1. **Tentativa de inputs matematicamente impossíveis (Dias Negativos):**
   * *Cenário:* Um usuário tenta burlar o sistema enviando um JSON para alugar um jogo por `-5` dias.
   * *Decisão:* Utilizamos Validadores customizados do Pydantic (`@model_validator`). A requisição é rejeitada com status 422 antes mesmo de chegar à camada de roteamento, poupando processamento do servidor e protegendo a integridade financeira do cálculo do valor base.

2. **Modificação em Estado Terminal:**
   * *Cenário:* Um usuário tenta alterar os dados ou finalizar novamente uma Sessão LAN que já está com o status "FINALIZADA".
   * *Decisão:* A regra de negócio no `Service` bloqueia a operação (Erro 400). Sessões finalizadas são imutáveis (estado terminal) para garantir que o histórico financeiro (`valor_total`) e de tempo (`fim`) nunca seja corrompido ou recalculado indevidamente.

3. **Concorrência e Esgotamento de Recurso Limitado (Estoque e Estações):**
   * *Cenário:* Dois usuários tentam alugar o último jogo disponível no catálogo ao mesmo tempo, ou sentar na mesma máquina.
   * *Decisão:* A API checa o estado em tempo real. Se o `estoque_disponivel` chegar a zero ou a estação mudar de "LIVRE" para "OCUPADA", a segunda requisição falha imediatamente (Erros INSUFFICIENT_STOCK ou STATION_UNAVAILABLE), impedindo saldo negativo no banco.

   ---

## Decisões de Design Justificadas 


**1. Modelagem dos Relacionamentos**
Optou-se por separar rigidamente `SessaoLan` (uso de hardware por tempo) e `TransacaoJogo` (locação/venda de mídia física). Embora ambos envolvam um usuário gastando dinheiro, o ciclo de vida é completamente diferente. Sessões dependem de um cronômetro e bloqueio de recurso físico único (Estação), enquanto transações dependem de controle de quantidade (Estoque). Misturá-los em uma única tabela de "Pedidos" criaria colunas nulas e lógicas muito complexas.

**2. Pydantic Validator vs. Camada de Service**
A validação foi dividida estrategicamente:
* **Pydantic (@model_validator):** Age como o "segurança da porta". Valida a sanidade e o formato dos dados (ex: `dias_aluguel` não pode ser negativo). Ele barra requisições absurdas com erro 422 antes mesmo de abrir uma conexão com o banco de dados.
* **Service:** Foca no estado do negócio. Verifica regras que exigem consulta ao banco, como "O usuário existe?" ou "A máquina está livre?".

**3. O Propósito da Migration 2**
A Migration 2 adicionou a coluna `multa_atraso_dia` na tabela de Jogos. Essa alteração refletiu um amadurecimento no entendimento do domínio: inicialmente focamos apenas no valor do aluguel, mas percebeu-se a necessidade de penalizar devoluções tardias de mídias físicas para manter o fluxo do estoque rodando. O banco de dados precisou evoluir para suportar essa nova regra financeira.

**4. Tratamento de Race Conditions (Concorrência)**
Se dois usuários tentarem alugar a última cópia de um jogo no mesmo milissegundo, a nossa arquitetura atual no Service faz a checagem do estado (`estoque_disponivel <= 0`) e deduz o valor em uma transação síncrona. Para um cenário de altíssima escala, a evolução natural deste design seria implementar um bloqueio de linha no banco de dados (ex: `SELECT ... FOR UPDATE` no SQLAlchemy) durante o processamento da transação pelo repositório.

**5. Estados Terminais**
O estado `FINALIZADA` em uma `SessaoLan` ou `CONCLUIDO` em uma Venda são **estados terminais**. Não faz sentido retornar de um estado terminal porque eles consolidam dados financeiros e temporais históricos. Se o preço da hora da estação mudar amanhã, o recálculo de uma sessão passada corromperia o caixa da LAN House. Estados terminais garantem a imutabilidade do faturamento.