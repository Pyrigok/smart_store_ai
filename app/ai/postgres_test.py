from sqlalchemy import create_engine, text

from app.settings import settings

engine = create_engine(settings.sqlalchemy_postgres_url)

with engine.connect() as connection:
    version = connection.execute(
        text("SELECT version();")
    ).scalar()

    current_db = connection.execute(
        text("SELECT current_database();")
    ).scalar()

    current_user = connection.execute(
        text("SELECT current_user;")
    ).scalar()

print("Database:", current_db)
print("User:", current_user)
print(version)
