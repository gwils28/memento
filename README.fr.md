*[English version](README.md)*

# Memento

Une application web « memento mori » personnelle : ta vie dessinée comme une grille de
semaines, vécues et restantes, jusqu'à une échéance que tu choisis. Une ligne par année
de vie, 52 cases par ligne.

- **Grille** : semaines vécues, semaine en cours, semaines restantes.
- **Parcours** : les périodes de vie colorent des plages de semaines, les jalons
  marquent une date.
- **Journal** : une note et une humeur par semaine, un rappel dans l'application pour
  la semaine en cours et une série de semaines renseignées.
- **Objectifs** : placés sur une date, avec les semaines restantes et le suivi de ce qui
  a été tenu ou abandonné.
- **Chiffres** : jours, semaines, week-ends, étés et anniversaires restants, et des
  compteurs personnalisés (« voir mes parents, 6 fois par an »).
- **Citation du jour** de Marc Aurèle, Sénèque et Épictète, dans des traductions du
  domaine public, avec leur référence.
- **Affiche** : la grille en SVG A3 ou A4, imprimable en PDF depuis le navigateur.
- **Échéance** : un âge cible, une date précise, ou une suggestion tirée de la table
  d'espérance de vie de l'Insee pour ton âge et ton sexe.
- **Mono-utilisateur, en local** : un mot de passe, tes données restent dans un volume
  PostgreSQL sur ta machine.
- Interface **bilingue** (français et anglais), thèmes clair et sombre.

Le périmètre et les règles du domaine sont dans [SPEC.md](SPEC.md).

## Lancer

Prérequis : Docker avec Compose, et [uv](https://docs.astral.sh/uv/) pour le script
d'initialisation.

```sh
make setup   # demande ton mot de passe d'accès, écrit .env (seul le haché est stocké)
make up      # construit et démarre l'application
```

Ouvre ensuite <http://127.0.0.1:8090>. L'application n'écoute que sur l'interface
locale ; mets `MEMENTO_BIND=0.0.0.0` dans `.env` pour y accéder depuis ton réseau
domestique.

## Développer

```sh
make check      # lint, tests (backend sur un PostgreSQL jetable), build du front
make dev-api    # API avec rechargement sur :8010, mot de passe « dev »
make dev-web    # serveur de dev Vite, qui relaie /api vers :8010
```

| Partie | Pile |
|---|---|
| `backend/` | Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL, géré avec uv |
| `frontend/` | SvelteKit (application monopage statique), TypeScript, Vitest |

## Source des données

La suggestion d'échéance utilise *Insee, Espérances de vie, bilan démographique 2022*
(<https://www.insee.fr/fr/statistiques/6686513>) : le nombre moyen d'années restant à
vivre à chaque âge, par sexe, pour la France en 2022. C'est une espérance de vie du
moment, pas une prévision individuelle. Le fichier brut est versionné avec son empreinte
SHA-256 et la table embarquée est reconstruite à partir de lui dans la CI.

Les citations viennent de Wikisource et ont été vérifiées sur les pages sources : Marc
Aurèle traduit par Jules Barthélemy-Saint-Hilaire (1876) et George Long (1862), Sénèque
par Joseph Baillard (1861, édition Hachette de 1914), Épictète par Jean-Marie Guyau
(1875) et George Long (1877).
