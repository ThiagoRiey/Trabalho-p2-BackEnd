# Usamos uma imagem leve do Python
FROM python:3.11-slim

# Definimos a pasta de trabalho dentro do contêiner
WORKDIR /app

# Instalamos dependências do sistema necessárias para compilar o driver do Postgres
RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*

# Copiamos o arquivo de dependências e instalamos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos o resto do código da aplicação
COPY . .

# Comando padrão para iniciar a API
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]