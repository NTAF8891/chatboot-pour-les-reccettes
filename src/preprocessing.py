"""Nettoyage du dataset de recettes.

Objectif :
- parser les colonnes ingredients/directions stockees comme listes texte ;
- normaliser les ingredients pour faciliter la recherche ;
- produire un fichier CSV propre dans data/processed.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import PROCESSED_DATA_PATH, RAW_DATA_PATH


UNITS = {
    "cup",
    "cups",
    "tablespoon",
    "tablespoons",
    "tbsp",
    "teaspoon",
    "teaspoons",
    "tsp",
    "pound",
    "pounds",
    "lb",
    "lbs",
    "ounce",
    "ounces",
    "oz",
    "gram",
    "grams",
    "g",
    "kg",
    "ml",
    "l",
    "pinch",
    "clove",
    "cloves",
    "slice",
    "slices",
}


def parse_list(value: object) -> list[str]:
    """Parse une cellule CSV contenant une liste Python/JSON sous forme de texte."""
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if pd.isna(value):
        return []

    text = str(value).strip()
    try:
        parsed = ast.literal_eval(text)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except (SyntaxError, ValueError):
        pass

    # Fallback utile si une cellule est une simple chaine separee par des virgules.
    return [item.strip() for item in text.split(",") if item.strip()]


def normalize_ingredient(ingredient: str) -> str:
    """Retire quantites, unites et ponctuation pour garder le nom de l'ingredient."""
    text = ingredient.lower()
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"\b\d+([./]\d+)?\b", " ", text)
    text = re.sub(r"[^a-zA-Z\s-]", " ", text)

    tokens = []
    for token in text.split():
        if token not in UNITS and len(token) > 1:
            tokens.append(token)

    return " ".join(tokens).strip()


def normalize_ingredients(ingredients: Iterable[str]) -> list[str]:
    """Normalise une liste d'ingredients et supprime les doublons."""
    cleaned = [normalize_ingredient(item) for item in ingredients]
    cleaned = [item for item in cleaned if item]
    return sorted(set(cleaned))


def clean_dataset(raw_path: Path = RAW_DATA_PATH, output_path: Path = PROCESSED_DATA_PATH) -> pd.DataFrame:
    """Charge, nettoie et sauvegarde le dataset de recettes."""
    df = pd.read_csv(raw_path)

    # On conserve les colonnes utiles au chatbot et a l'analyse.
    expected_columns = [
        "recipe_title",
        "category",
        "subcategory",
        "description",
        "ingredients",
        "directions",
        "num_ingredients",
        "num_steps",
    ]
    missing = [column for column in expected_columns if column not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans le dataset: {missing}")

    cleaned = df[expected_columns].dropna(subset=["recipe_title", "ingredients", "directions"]).copy()
    cleaned["ingredients_list"] = cleaned["ingredients"].apply(parse_list)
    cleaned["directions_list"] = cleaned["directions"].apply(parse_list)
    cleaned["clean_ingredients"] = cleaned["ingredients_list"].apply(normalize_ingredients)

    # Ces textes servent aux modeles de similarite.
    cleaned["ingredients_text"] = cleaned["clean_ingredients"].apply(lambda items: " ".join(items))
    cleaned["recipe_text"] = (
        cleaned["recipe_title"].fillna("")
        + " "
        + cleaned["category"].fillna("")
        + " "
        + cleaned["ingredients_text"].fillna("")
    )

    cleaned = cleaned[cleaned["clean_ingredients"].apply(len) > 0].reset_index(drop=True)

    # JSON strings : format simple a relire depuis pandas sans perdre les listes.
    for column in ["ingredients_list", "directions_list", "clean_ingredients"]:
        cleaned[column] = cleaned[column].apply(json.dumps)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)
    return cleaned


if __name__ == "__main__":
    data = clean_dataset()
    print(f"Dataset nettoye: {len(data)} recettes sauvegardees dans {PROCESSED_DATA_PATH}")
