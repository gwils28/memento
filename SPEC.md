# Memento - spécification

Issue de l'interview du 17 décembre 2026. Ce fichier est la référence : toute déviation
est consignée dans `docs/implementation-notes.md`.

## 1. Objet

Une application « memento mori » personnelle : la vie affichée en semaines, vécues et
restantes, jusqu'à une échéance choisie. Autour de cette grille : périodes et jalons de
vie, journal hebdomadaire, statistiques, objectifs.

## 2. Décisions de l'interview

| Sujet | Décision |
|---|---|
| Plateforme | Application web avec backend |
| Utilisateurs | Un seul (le propriétaire de l'instance) |
| Hébergement | Local, `docker compose` |
| Pile technique | FastAPI, PostgreSQL, Svelte |
| Échéance | Âge cible ou date saisis, avec suggestion INSEE par défaut |
| Grille | Une ligne par année de vie, 52 cases par ligne |
| Accès | Mot de passe unique, haché, défini dans `.env` |
| Langue | Interface bilingue FR/EN, français par défaut |
| Dépôt | Public, `gwils28/memento`, sans donnée personnelle |
| Fonctions v1 | Périodes et jalons, journal, statistiques et compteurs, objectifs |
| Compléments | Citations stoïciennes, rappel hebdomadaire, affiche imprimable |
| Écarté | Export / import JSON des données |
| Livraison | Tranches verticales, une pull request par tranche |

## 3. Règles du domaine

### Découpage en semaines

- L'année de vie `y` (l'âge) commence au `y`-ième anniversaire. Une personne née un
  29 février fête ses anniversaires le 28 février les années non bissextiles.
- La semaine `w` (0 à 51) de l'année `y` commence à `anniversaire(y) + 7 * w` jours.
  Les semaines 0 à 50 durent 7 jours ; la semaine 51 absorbe le reliquat (8 ou 9 jours)
  et se termine la veille de l'anniversaire suivant.
- Tous les intervalles sont semi-ouverts dans le code : `[début, fin)`.
- L'indice global d'une semaine est `y * 52 + w`. La case d'une date est unique.
- « Aujourd'hui » est évalué côté serveur dans le fuseau `MEMENTO_TZ`
  (`Europe/Paris` par défaut), jamais dans celui du navigateur.

### Échéance

- L'échéance est stockée comme une date, avec son mode : `insee`, `age` ou `date`.
- Suggestion INSEE : âge révolu aujourd'hui + espérance de vie à cet âge, pour le sexe
  choisi (table de l'année la plus récente du fichier). Sans sexe renseigné : moyenne
  simple des deux tables, annoncée comme telle dans l'interface.
- Source : Insee, « Espérances de vie », données détaillées du bilan démographique 2022
  (statistiques de l'état civil et estimations de population, France entière),
  <https://www.insee.fr/fr/statistiques/6686513>. C'est une espérance de vie du moment
  (conditions de mortalité de l'année), pas une prévision individuelle : l'interface le
  dit.
- La grille s'arrête à la ligne de l'échéance. Si l'échéance est dépassée, les semaines
  vécues au-delà sont affichées comme semaines « en plus » et le restant vaut zéro.

### Données

- Profil (une seule ligne) : date de naissance, sexe (facultatif), échéance et mode.
- Période : libellé, couleur de la charte, date de début, date de fin incluse
  (vide = en cours).
- Jalon : libellé, date, note facultative.
- Entrée de journal : une par semaine (indice global), note libre, humeur de 1 à 5
  facultative.
- Objectif : titre, note, date cible, statut (`open`, `done`, `dropped`).
- Compteur : libellé, fréquence par an, date de fin facultative (« voir mes parents,
  6 fois par an »). Donne le nombre d'occurrences restantes.
- La date de naissance ne peut plus changer dès qu'une entrée de journal existe (les
  entrées sont indexées par semaine de vie).

## 4. Fonctionnalités

1. **Grille** : semaines vécues, semaine en cours, semaines restantes ; périodes en
   couleur, jalons, semaines renseignées, objectifs ; clic sur une case = détail de la
   semaine.
2. **Statistiques** : semaines et jours vécus et restants, pourcentage écoulé, étés,
   week-ends et anniversaires restants, compte à rebours vers les jalons à venir,
   compteurs personnalisés.
3. **Périodes et jalons** : création, modification, suppression, passés ou futurs.
4. **Journal** : note et humeur par semaine ; rappel à l'accueil si la semaine en cours
   n'est pas renseignée ; série de semaines renseignées d'affilée.
5. **Objectifs** : placés sur une date future, semaines restantes, suivi de ce qui a été
   tenu.
6. **Citation du jour** : Marc Aurèle, Sénèque, Épictète, traductions du domaine public,
   en français et en anglais, avec la référence du passage.
7. **Affiche** : la grille en SVG (A3 ou A4) aux couleurs de la charte, et une page
   d'impression pour en tirer un PDF depuis le navigateur.

## 5. Architecture

- `backend/` : FastAPI, SQLAlchemy 2, Alembic, psycopg 3, géré avec `uv`. Le domaine
  (`weeks`, `insee`, `stats`) est pur et testé sans base.
- `frontend/` : SvelteKit en mode SPA statique, TypeScript, servi par le backend.
- `compose.yaml` : deux services, `db` (PostgreSQL, volume nommé, non publié) et `app`
  (publié sur `127.0.0.1:8090` par défaut).
- Authentification : `MEMENTO_PASSWORD_HASH` (argon2) et `MEMENTO_SECRET_KEY` dans
  `.env` ; session par cookie signé, `HttpOnly`, `SameSite=Strict` ; tentatives de
  connexion limitées.
- Charte graphique : <https://gwils28.github.io/charte/>. Vert mousse `#2E6218`, ambre,
  neutres teintés, rouge brique en appoint ; Archivo (titres), IBM Plex Sans (texte),
  IBM Plex Mono (dates, chiffres) ; modes clair et sombre. Polices embarquées, aucune
  requête vers un CDN.
- Textes d'interface dans des dictionnaires `fr` et `en` ; un test vérifie que les deux
  ont les mêmes clés.

## 6. Méthode

Règles de <https://github.com/gwils28/gwils28.github.io/blob/master/content/posts/claude-code-methode-revisee/index.md> :

- test d'abord pour le domaine ; rien n'est fini sans preuve (`make check`, CI verte) ;
- un sujet par commit, messages *Conventional Commits*, aucune ligne de co-auteur ;
- une pull request par tranche, fusionnée quand la CI passe ;
- les chiffres ont une provenance (fichier INSEE versionné avec son empreinte SHA-256) ;
- relecture en contexte neuf avant de fusionner le socle.

## 7. Tranches

1. Socle : authentification, profil, échéance INSEE, grille.
2. Statistiques et compteurs.
3. Périodes et jalons.
4. Journal et rappel hebdomadaire.
5. Objectifs.
6. Citations et affiche imprimable.
