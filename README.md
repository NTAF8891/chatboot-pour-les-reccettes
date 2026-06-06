# FrigoChef - Chatbot de recettes avec LLM

FrigoChef est un projet pratique pour le cours Large Language Models. Le but est de recommander des recettes de cuisine a partir des ingredients disponibles dans le frigo d'un utilisateur.

## Problematique

Comment concevoir un chatbot capable de recommander des recettes pertinentes a partir d'une liste d'ingredients fournie par l'utilisateur, en utilisant un jeu de donnees textuel et des methodes de traitement automatique du langage ?

## Cas d'usage

L'utilisateur saisit par exemple :

```text
chicken, rice, tomato, onion
```

Le systeme recherche dans une base de recettes les plats les plus compatibles, puis retourne une reponse lisible avec :

- la meilleure recette ;
- les ingredients reconnus ;
- les ingredients potentiellement manquants ;
- les premieres etapes de preparation ;
- quelques alternatives.

Comme le dataset est en anglais, le code traduit aussi quelques ingredients francais courants, par exemple `poulet`, `riz`, `tomate`, `oignon`, `pates`, `oeuf`, `fromage`.

## Jeu de donnees

Dataset utilise : **Recipes Dataset : 64k Dishes** sur Kaggle.

Lien : https://www.kaggle.com/datasets/prashantsingh001/recipes-dataset-64k-dishes

Le dataset contient notamment :

- `recipe_title` : nom de la recette ;
- `category` et `subcategory` : categorie culinaire ;
- `ingredients` : liste des ingredients ;
- `directions` : etapes de preparation ;
- `num_ingredients` et `num_steps` : statistiques simples.

Le fichier brut doit etre place dans :

```text
data/raw/1_Recipe_csv.csv
```

## Methode

Le projet suit une approche simple de type RAG :

1. nettoyage du dataset ;
2. normalisation des ingredients ;
3. vectorisation des recettes avec TF-IDF ;
4. calcul de similarite entre ingredients utilisateur et recettes ;
5. classement des recettes ;
6. generation d'une reponse de chatbot controlee par les donnees retrouvees.

Une option `RETRIEVAL_METHOD=embeddings` permet aussi d'utiliser un modele pre-entraine Sentence-BERT (`sentence-transformers/all-MiniLM-L6-v2`) pour comparer les recettes et la requete utilisateur dans un espace semantique.

Le score final combine :

- une similarite TF-IDF ;
- une couverture des ingredients disponibles.

## Structure

```text
.
|-- app.py
|-- data/
|   |-- raw/
|   `-- processed/
|-- notebooks/
|   `-- 01_evaluation_recipes.ipynb
|-- src/
|   |-- chatbot.py
|   |-- config.py
|   |-- evaluation.py
|   |-- preprocessing.py
|   `-- retrieval.py
|-- .env.example
|-- requirements.txt
`-- README.md
```

## Installation

Creer un environnement virtuel :

```bash
python -m venv .venv
```

Activer l'environnement sous Windows PowerShell :

```bash
.\.venv\Scripts\Activate.ps1
```

Installer les dependances :

```bash
pip install -r requirements.txt
```

## Configuration

Le fichier `.env` contient les chemins et options principales :

```text
RAW_DATA_PATH=data/raw/1_Recipe_csv.csv
PROCESSED_DATA_PATH=data/processed/recipes_clean.csv
RETRIEVAL_METHOD=tfidf
TOP_K=5
USE_LOCAL_LLM=false
LOCAL_LLM_MODEL=google/flan-t5-small
```

Pour tester le modele pre-entraine d'embeddings :

```text
RETRIEVAL_METHOD=embeddings
```

## Preprocessing

Lancer le nettoyage :

```bash
python -m src.preprocessing
```

Cela genere :

```text
data/processed/recipes_clean.csv
```

## Lancer le chatbot

```bash
streamlit run app.py
```

Puis saisir une liste d'ingredients separes par des virgules.

## Evaluation

Lancer :

```bash
python -m src.evaluation
```

Un notebook d'analyse est aussi disponible :

```text
notebooks/01_evaluation_recipes.ipynb
```

Il permet de tester plusieurs listes d'ingredients, afficher les recettes recommandees, calculer les indicateurs et generer des graphiques.

Une interpretation redigee des resultats est disponible dans :

```text
reports/interpretation_resultats.md
```

Metriques utilisees :

- `ingredient_coverage` : proportion d'ingredients de la recette deja disponibles ;
- `missing_ingredients` : nombre d'ingredients manquants ;
- `score` : score hybride utilise pour classer les recettes.
- `Precision@k`, `Hit@k`, `MRR` et `NDCG@k` dans le notebook d'evaluation, apres transformation des resultats en recettes pertinentes ou non selon un seuil de couverture.

## Resultats attendus

Pour une requete comme :

```text
chicken, rice, tomato, onion
```

Le systeme doit proposer des recettes contenant une partie importante de ces ingredients, afficher les ingredients reconnus, puis donner les principales instructions de cuisine.

## Limites

- Le dataset est en anglais. Une petite traduction francais vers anglais est incluse, mais elle ne couvre pas encore tous les ingredients.
- Le nettoyage des quantites et unites reste approximatif.
- Le systeme recommande des recettes existantes plutot que d'inventer totalement une nouvelle recette.
- Une evaluation humaine reste utile pour juger la qualite culinaire reelle des suggestions.

## Ameliorations possibles

- ajouter un modele d'embeddings comme Sentence-BERT ;
- traduire les ingredients francais vers l'anglais ;
- integrer un vrai modele generatif local ;
- ajouter des filtres : vegetarien, temps de preparation, allergenes ;
- deployer l'application sur Streamlit Cloud.
