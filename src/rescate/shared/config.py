"""Configuración de la aplicación, leída de variables de entorno (ver .env.example)."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    entorno: Literal["local", "pruebas", "produccion"] = "local"
    nivel_log: str = "INFO"

    # Sin DATABASE_URL la aplicación usa la unidad de trabajo y el outbox en memoria.
    database_url: str | None = None
    bd_timeout_conexion_s: float = 2.0
    bd_timeout_sentencia_ms: int = 5000

    # "fake": actor por cabeceras X-Actor-* y autorización simulada (hasta que IAM se integre).
    # "iam": el contexto IAM provee el actor y la autorización.
    autenticacion: Literal["fake", "iam"] = "fake"

    # Segundos entre publicaciones del outbox; 0 desactiva el publicador en segundo plano.
    outbox_intervalo_s: float = 2.0

    gemini_api_key: str | None = None
    gemini_modelo: str = "gemini-3.8-flash"


@lru_cache
def configuracion() -> Configuracion:
    return Configuracion()
