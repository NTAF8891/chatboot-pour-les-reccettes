"""Application Streamlit du chatbot FrigoChef."""

from pathlib import Path

import streamlit as st

from src.chatbot import build_recipe_answer
from src.config import PROCESSED_DATA_PATH, TOP_K
from src.preprocessing import clean_dataset
from src.retrieval import RecipeRecommender


st.set_page_config(page_title="FrigoChef", page_icon="FC", layout="centered")


@st.cache_data
def ensure_processed_dataset() -> str:
    """Cree le dataset nettoye si le fichier processed n'existe pas encore."""
    if not Path(PROCESSED_DATA_PATH).exists():
        clean_dataset()
    return str(PROCESSED_DATA_PATH)


@st.cache_resource
def load_recommender() -> RecipeRecommender:
    """Charge le moteur de recommandation une seule fois pour accelerer le chatbot."""
    ensure_processed_dataset()
    return RecipeRecommender()


st.title("FrigoChef")
st.subheader("Chatbot de recettes avec les ingredients de ton frigo")

ingredients = st.text_input(
    "Ingredients disponibles",
    placeholder="Exemple : chicken, rice, tomato, onion",
)

top_k = st.slider("Nombre de recettes proposees", min_value=1, max_value=10, value=TOP_K)

if st.button("Trouver des recettes", type="primary"):
    if not ingredients.strip():
        st.warning("Ajoute au moins quelques ingredients separes par des virgules.")
    else:
        with st.spinner("Recherche des meilleures recettes..."):
            recommender = load_recommender()
            results = recommender.recommend(ingredients, top_k=top_k)
            answer = build_recipe_answer(ingredients, results)

        st.markdown(answer)

        with st.expander("Details des scores"):
            for result in results:
                st.write(
                    {
                        "recette": result.title,
                        "categorie": result.category,
                        "score": round(result.score, 3),
                        "ingredients_reconnus": result.matched_ingredients,
                        "ingredients_manquants_exemples": result.missing_ingredients,
                    }
                )
