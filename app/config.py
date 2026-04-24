from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Matchfire"
    admin_email: str = "admin@matchfire.com.br"
    database_url: str = "sqlite:///./matchfire.db"
    
    class Config:
        env_file = ".env"

settings = Settings()
