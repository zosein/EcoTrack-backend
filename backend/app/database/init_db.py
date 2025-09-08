from app.database.database import engine, Base
from app.models.consumo import Consumo, Objetivos
from app.models.meta import Meta

def init_db():
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas e atualizadas com sucesso!")


if __name__ == "__main__":  
    init_db()