"""Evaluation simple des recommandations.

Les metriques sont adaptees au cas d'usage :
- ingredient_coverage : part des ingredients de la recette disponibles chez l'utilisateur ;
- missing_ingredients : nombre d'ingredients manquants ;
- score moyen : score hybride TF-IDF + couverture.
"""

from __future__ import annotations

import pandas as pd

from src.config import TOP_K
from src.retrieval import RecipeRecommender


TEST_QUERIES = [
    "chicken, rice, tomato, onion",
    "potato, cheese, egg",
    "pasta, garlic, olive oil, parmesan",
    "salmon, lemon, butter",
    "flour, sugar, milk, egg",
]


def evaluate_queries(queries: list[str] = TEST_QUERIES, top_k: int = TOP_K) -> pd.DataFrame:
    """Evalue le systeme sur quelques requetes representatives."""
    recommender = RecipeRecommender()
    rows = []

    for query in queries:
        results = recommender.recommend(query, top_k=top_k)
        for rank, result in enumerate(results, start=1):
            total_recipe_ingredients = len(result.ingredients)
            coverage = len(result.matched_ingredients) / max(total_recipe_ingredients, 1)
            rows.append(
                {
                    "query": query,
                    "rank": rank,
                    "recipe_title": result.title,
                    "score": result.score,
                    "matched_ingredients": len(result.matched_ingredients),
                    "missing_ingredients": len(result.missing_ingredients),
                    "ingredient_coverage": coverage,
                }
            )

    return pd.DataFrame(rows)


if __name__ == "__main__":
    report = evaluate_queries()
    print(report)
    print("\nMoyennes par rang:")
    print(report.groupby("rank")[["score", "ingredient_coverage"]].mean())
