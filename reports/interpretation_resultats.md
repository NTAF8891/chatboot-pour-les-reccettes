# Interpretation des resultats

## Objectif de l'evaluation

L'objectif de cette evaluation est de mesurer si le chatbot **FrigoChef** est capable de recommander des recettes pertinentes a partir d'une liste d'ingredients fournie par l'utilisateur.

Le systeme a ete teste avec plusieurs requetes representant des situations realistes, par exemple :

- `poulet, riz, tomate, oignon`
- `oeuf, fromage, pomme de terre`
- `pates, ail, parmesan, huile olive`
- `saumon, citron, beurre`
- `farine, sucre, lait, oeuf`

Les memes requetes ont aussi ete testees en anglais afin de verifier que le systeme fonctionne correctement avec le dataset d'origine, qui est en anglais.

## Resultats globaux

Les moyennes obtenues sur l'ensemble des recommandations sont les suivantes :

| Metrique | Valeur moyenne | Interpretation |
|---|---:|---|
| Score global | 0.437 | Score hybride utilise pour classer les recettes |
| Query coverage | 0.963 | Le systeme retrouve en moyenne 96,3 % des ingredients fournis par l'utilisateur |
| Recipe coverage | 0.451 | En moyenne, 45,1 % des ingredients d'une recette recommandee sont deja disponibles |
| Missing count | 4.6 | Il manque en moyenne environ 4 a 5 ingredients pour realiser completement une recette |

Ces resultats montrent que le chatbot retrouve tres bien les ingredients saisis par l'utilisateur. Le `query_coverage` est tres eleve, ce qui signifie que les recettes proposees contiennent presque toujours les ingredients principaux du frigo.

En revanche, le `recipe_coverage` est plus faible. Cela signifie que les recettes recommandees utilisent bien les ingredients de l'utilisateur, mais qu'elles demandent souvent plusieurs ingredients supplementaires. Ce resultat est logique, car les recettes du dataset sont completes et contiennent souvent des assaisonnements, sauces, epices ou ingredients secondaires.

## Analyse selon le rang des recommandations

| Rang | Score moyen | Query coverage | Recipe coverage | Ingredients manquants |
|---:|---:|---:|---:|---:|
| 1 | 0.454 | 0.938 | 0.421 | 5.50 |
| 2 | 0.443 | 0.938 | 0.421 | 5.38 |
| 3 | 0.432 | 0.938 | 0.484 | 3.63 |
| 4 | 0.430 | 1.000 | 0.445 | 4.63 |
| 5 | 0.427 | 1.000 | 0.486 | 3.88 |

Le score moyen diminue legerement lorsque le rang augmente, ce qui indique que le modele classe globalement les recettes dans un ordre coherent : les premieres recommandations sont celles que le modele juge les plus proches.

Cependant, on remarque que les rangs 4 et 5 ont parfois une meilleure couverture des ingredients utilisateur que les premiers rangs. Cela montre que le score final ne depend pas uniquement du nombre d'ingredients retrouves. Il prend aussi en compte la similarite textuelle TF-IDF entre la requete et le texte de la recette.

Cette observation est importante : le modele ne fait pas seulement un matching exact d'ingredients, il combine une approche lexicale avec une logique de score. Cela rend les resultats plus souples, mais peut aussi placer une recette avec moins d'ingredients communs avant une recette plus simple.

## Analyse qualitative des meilleures recommandations

| Requete | Meilleure recette | Query coverage | Recipe coverage | Ingredients manquants |
|---|---|---:|---:|---:|
| poulet, riz, tomate, oignon | Onion Rice | 0.75 | 0.60 | 2 |
| oeuf, fromage, pomme de terre | Lazy Perogies | 1.00 | 0.25 | 9 |
| pates, ail, parmesan, huile olive | Chicken Parmesan Pasta Casserole | 1.00 | 0.36 | 7 |
| saumon, citron, beurre | Easy 5-Ingredient Salmon | 1.00 | 0.50 | 3 |
| farine, sucre, lait, oeuf | Holiday Star Bread | 1.00 | 0.44 | 5 |

Les resultats sont globalement pertinents :

- Pour `saumon, citron, beurre`, le systeme recommande **Easy 5-Ingredient Salmon**, ce qui est tres coherent.
- Pour `pates, ail, parmesan, huile olive`, le systeme propose une recette de pates au parmesan, ce qui correspond bien aux ingredients donnes.
- Pour `farine, sucre, lait, oeuf`, le systeme propose une recette de pain/patisserie, ce qui est logique avec ces ingredients.

Certains resultats sont pertinents mais incomplets. Par exemple, **Lazy Perogies** correspond bien a `oeuf, fromage, pomme de terre`, mais la recette demande beaucoup d'ingredients supplementaires. Cela montre que le chatbot est bon pour trouver des recettes proches, mais qu'il ne garantit pas toujours que l'utilisateur possede presque tous les ingredients necessaires.

## Metriques de recommandation

Avec un seuil de pertinence fixe a `query_coverage >= 0.50`, les resultats sont :

| Metrique | Top 1 | Top 3 | Top 5 |
|---|---:|---:|---:|
| Precision@k | 1.00 | 1.00 | 1.00 |
| Hit@k | 1.00 | 1.00 | 1.00 |
| MRR@k | 1.00 | 1.00 | 1.00 |
| NDCG@k | 1.00 | 1.00 | 1.00 |

Ces resultats indiquent que, selon la definition automatique de la pertinence, toutes les requetes ont au moins une bonne recette des le premier resultat. Le systeme place donc toujours une recette pertinente tres haut dans le classement.

Cependant, il faut interpreter ces scores avec prudence. Le seuil de pertinence repose uniquement sur la couverture des ingredients utilisateur. Or, une recette peut contenir les ingredients principaux tout en demandant beaucoup d'autres ingredients. Cela explique pourquoi les metriques de ranking sont parfaites alors que le `missing_count` reste parfois eleve.

## Analyse du seuil de pertinence

Les seuils testes sont :

- 0.25 : evaluation tolerante ;
- 0.50 : evaluation moyenne ;
- 0.75 : evaluation stricte.

Les metriques restent a 1.00 meme avec un seuil de 0.75. Cela signifie que les requetes de test sont relativement faciles pour le systeme : les ingredients fournis sont assez classiques et apparaissent souvent clairement dans les recettes du dataset.

Pour une evaluation plus difficile, il serait utile d'ajouter :

- des requetes avec peu d'ingredients, par exemple `riz, oeuf` ;
- des ingredients plus rares ;
- des requetes avec des ingredients qui ne vont pas naturellement ensemble ;
- des requetes en francais avec des mots non presents dans le dictionnaire de traduction.

## Limites observees

La principale limite est que le systeme maximise surtout la correspondance entre les ingredients utilisateur et les recettes. Il ne prend pas encore assez en compte la faisabilite complete de la recette.

Par exemple, une recette peut etre consideree pertinente parce qu'elle contient `pates`, `ail`, `parmesan` et `huile olive`, mais elle peut aussi demander du vin, de la mozzarella, de la chapelure ou une sauce specifique. Pour un utilisateur, cette recette peut donc etre moins pratique qu'une recette plus simple avec moins d'ingredients manquants.

Une autre limite vient du dataset en anglais. La traduction francais vers anglais fonctionne pour les ingredients courants, mais elle reste limitee. Si l'utilisateur saisit un ingredient francais non reconnu, le matching peut etre moins bon.

## Conclusion

Les resultats montrent que FrigoChef est capable de recommander des recettes pertinentes a partir d'ingredients disponibles dans un frigo. Le systeme retrouve tres bien les ingredients saisis par l'utilisateur, avec un `query_coverage` moyen de 96,3 %. Les metriques de recommandation comme Precision@k, Hit@k, MRR et NDCG montrent que les recettes pertinentes apparaissent des les premiers resultats.

Cependant, l'analyse montre aussi que le systeme peut proposer des recettes contenant plusieurs ingredients supplementaires. Pour ameliorer le chatbot, il serait pertinent d'ajouter une penalisation plus forte du nombre d'ingredients manquants, ou de proposer un mode "recette simple" qui favorise les recettes realisables avec le minimum d'ingredients additionnels.

Ainsi, le modele constitue une base solide pour un chatbot de recommandation culinaire, mais il pourrait etre ameliore avec une evaluation humaine plus large et une meilleure prise en compte de la faisabilite pratique des recettes.
