"""Logique de reponse du chatbot FrigoChef."""

from __future__ import annotations

from src.retrieval import RecipeResult


def build_recipe_answer(user_ingredients: str, results: list[RecipeResult]) -> str:
    """Construit une reponse naturelle a partir des recettes recommandees."""
    if not results:
        return (
            "Je n'ai pas trouve assez d'ingredients exploitables. "
            "Essaie avec une liste comme: chicken, rice, tomato, onion."
        )

    best = results[0]
    matched = ", ".join(best.matched_ingredients) if best.matched_ingredients else "aucun exact"
    missing = ", ".join(best.missing_ingredients) if best.missing_ingredients else "aucun ingredient important"

    steps = best.directions[:4]
    formatted_steps = "\n".join([f"{i + 1}. {step}" for i, step in enumerate(steps)])

    alternatives = "\n".join(
        [f"- {recipe.title} (score: {recipe.score:.2f})" for recipe in results[1:]]
    )

    # La reponse reste controlee par les donnees pour eviter d'inventer une recette.
    answer = f"""Avec tes ingredients ({user_ingredients}), la meilleure idee est :

{best.title}

Ingredients de ton frigo reconnus : {matched}
Ingredients potentiellement manquants : {missing}

Preparation simplifiee :
{formatted_steps}

Autres recettes possibles :
{alternatives if alternatives else "- Pas d'autre suggestion assez proche."}
"""
    return answer.strip()
