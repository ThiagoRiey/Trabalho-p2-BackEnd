import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker    

DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:postgres@db:5432/lanhouse"
)

#Motor de conexão 
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True, #ajuda a recuperar conexões perdidas com o conteiner 
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)#Criação de Sessões

# Esta é a classe Base moderna do SQLAlchemy 2.0 que os nossos models importam
class Base(DeclarativeBase):
    pass

# Dependência essencial que limpa a memória fechando a conexão após cada requisição
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

        