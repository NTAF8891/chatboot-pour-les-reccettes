"""Moteur de recommandation de recettes par ingredients."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import PROCESSED_DATA_PATH, RETRIEVAL_METHOD
from src.preprocessing import normalize_ingredients, parse_list


FRENCH_TO_ENGLISH_INGREDIENTS = {
    "ail": "garlic",
    "beurre": "butter",
    "boeuf": "beef",
    "carotte": "carrot",
    "carottes": "carrot",
    "champignon": "mushroom",
    "champignons": "mushroom",
    "citron": "lemon",
    "courgette": "zucchini",
    "creme": "cream",
    "farine": "flour",
    "fromage": "cheese",
    "huile olive": "olive oil",
    "lait": "milk",
    "oeuf": "egg",
    "oeufs": "egg",
    "oignon": "onion",
    "oignons": "onion",
    "pain": "bread",
    "parmesan": "parmesan",
    "pates": "pasta",
    "poisson": "fish",
    "poivre": "pepper",
    "poivron": "bell pepper",
    "pomme de terre": "potato",
    "pommes de terre": "potato",
    "porc": "pork",
    "poulet": "chicken",
    "riz": "rice",
    "saumon": "salmon",
    "sel": "salt",
    "sucre": "sugar",
    "tomate": "tomato",
    "tomates": "tomato",
}


@dataclass
class RecipeResult:
    """Resultat retourne au chatbot pour une recette candidate."""

    title: str
    category: str
    ingredients: list[str]
    directions: list[str]
    matched_ingredients: list[str]
    missing_ingredients: list[str]
    score: float


def _read_json_list(value: object) -> list[str]:
    """Relit les listes sauvegardees en JSON dans le CSV nettoye."""
    if isinstance(value, list):
        return value
    if pd.isna(value):
        return []
    try:
        parsed = json.loads(str(value))
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
    except json.JSONDecodeError:
        return parse_list(value)
    return []


def translate_user_ingredients(raw_items: list[str]) -> list[str]:
    """Traduit quelques ingredients francais frequents vers l'anglais du dataset."""
    translated = []
    for item in raw_items:
        normalized = item.strip().lower()
        translated.append(FRENCH_TO_ENGLISH_INGREDIENTS.get(normalized, item))
    return translated


def ingredient_matches(user_items: list[str], recipe_items: list[str]) -> tuple[list[str], list[str], float]:
    """Calcule les correspondances avec un matching partiel plus souple."""
    matched_users = []
    matched_recipe_items = set()

    for user_item in user_items:
        user_tokens = set(user_item.split())
        for recipe_item in recipe_items:
            recipe_tokens = set(recipe_item.split())
            has_substring_match = user_item in recipe_item or recipe_item in user_item
            has_token_match = bool(user_tokens.intersection(recipe_tokens))
            if has_substring_match or has_token_match:
                matched_users.append(user_item)
                matched_recipe_items.add(recipe_item)
                break

    missing_recipe_items = [item for item in recipe_items if item not in matched_recipe_items]
    coverage = len(set(matched_users)) / max(len(set(user_items)), 1)
    return sorted(set(matched_users)), missing_recipe_items, coverage


class RecipeRecommender:
    """Recommande les recettes les plus proches des ingredients utilisateur."""

    def __init__(self, data_path: Path = PROCESSED_DATA_PATH, method: str = RETRIEVAL_METHOD):
        self.data_path = data_path
        self.method = method
        self.df = pd.read_csv(data_path)
        self.df["clean_ingredients_list"] = self.df["clean_ingredients"].apply(_read_json_list)
        self.df["ingredients_list"] = self.df["ingredients_list"].apply(_read_json_list)
        self.df["directions_list"] = self.df["directions_list"].apply(_read_json_list)

        if self.method == "embeddings":
            # Mode pre-entraine : Sentence-BERT transforme recettes et requetes en vecteurs semantiques.
            from sentence_transformers import SentenceTransformer

            self.encoder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
            self.recipe_vectors = self.encoder.encode(
                self.df["recipe_text"].fillna("").tolist(),
                normalize_embeddings=True,
                show_progress_bar=True,
            )
            self.vectorizer = None
        else:
            # TF-IDF est rapide, explicable, et constitue une baseline solide.
            self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
            self.recipe_vectors = self.vectorizer.fit_transform(self.df["recipe_text"].fillna(""))
            self.encoder = None

    def recommend(self, user_ingredients: str | list[str], top_k: int = 5) -> list[RecipeResult]:
        """Retourne les recettes les plus pertinentes pour les ingredients donnes."""
        if isinstance(user_ingredients, str):
            raw_items = [item.strip() for item in user_ingredients.split(",") if item.strip()]
        else:
            raw_items = user_ingredients

        clean_items = normalize_ingredients(translate_user_ingredients(raw_items))
        if not clean_items:
            return []

        query_text = " ".join(clean_items)

        if self.method == "embeddings":
            query_vector = self.encoder.encode([query_text], normalize_embeddings=True)
            semantic_scores = np.matmul(self.recipe_vectors, query_vector[0])
        else:
            query_vector = self.vectorizer.transform([query_text])
            semantic_scores = cosine_similarity(query_vector, self.recipe_vectors).ravel()

        # Score hybride : similarite texte + couverture des ingredients.
        overlap_scores = []
        matched_values = []
        missing_values = []

        for ingredients in self.df["clean_ingredients_list"]:
            matched, missing, coverage = ingredient_matches(clean_items, ingredients)
            overlap_scores.append(coverage)
            matched_values.append(matched)
            missing_values.append(missing)

        final_scores = 0.65 * semantic_scores + 0.35 * np.array(overlap_scores)
        best_indices = np.argsort(final_scores)[::-1][:top_k]

        results = []
        for index in best_indices:
            row = self.df.iloc[index]
            results.append(
                RecipeResult(
                    title=str(row["recipe_title"]),
                    category=str(row.get("category", "")),
                    ingredients=row["ingredients_list"],
                    directions=row["directions_list"],
                    matched_ingredients=matched_values[index],
                    missing_ingredients=missing_values[index][:8],
                    score=float(final_scores[index]),
                )
            )
        return results
