"""Configuration centralisee du projet.

Le fichier .env permet de changer les chemins et options sans modifier le code.
"""

from pathlib import Path

import os


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_env_file(path: Path) -> None:
    """Charge .env sans bloquer si python-dotenv n'est pas encore installe."""
    try:
        from dotenv import load_dotenv

        load_dotenv(path)
        return
    except ModuleNotFoundError:
        pass

    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


load_env_file(PROJECT_ROOT / ".env")


def project_path(value: str) -> Path:
    """Convertit un chemin relatif du .env en chemin absolu du projet."""
    path = Path(value)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


RAW_DATA_PATH = project_path(os.getenv("RAW_DATA_PATH", "data/raw/1_Recipe_csv.csv"))
PROCESSED_DATA_PATH = project_path(
    os.getenv("PROCESSED_DATA_PATH", "data/processed/recipes_clean.csv")
)
RETRIEVAL_METHOD = os.getenv("RETRIEVAL_METHOD", "tfidf").lower()
TOP_K = int(os.getenv("TOP_K", "5"))
USE_LOCAL_LLM = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "google/flan-t5-small")
