# Notes d'implémentation

Déviations par rapport à `SPEC.md` et choix faits en cours de route, par tranche.

## Tranche 1 : socle et grille

- **Identité des commits** : `gwils28 <10559068+gwils28@users.noreply.github.com>`,
  comme sur les autres dépôts publics du compte, plutôt que l'adresse de la
  configuration git globale. Le dépôt étant public, l'adresse personnelle n'y figure
  pas.
- **Suggestion Insee** : l'espérance de vie restante est interpolée linéairement entre
  l'âge révolu et l'âge suivant, selon la fraction d'année écoulée depuis
  l'anniversaire, puis ajoutée à la date du jour (année de 365,25 jours). Le fichier le
  plus récent trouvé avec une valeur par âge de 0 à 100 ans est celui du bilan
  démographique 2022 (année 2022, provisoire).
- **Fichier Insee** : classeur au format OOXML « strict », illisible par openpyxl. Le
  script de construction le lit avec la bibliothèque standard.
- **Décompte** : l'échéance est exclusive (une échéance le jour des 85 ans donne
  85 lignes exactement, la dernière semaine est celle de la veille). La semaine en
  cours n'est ni vécue, ni restante, ni « en plus ». Vécues = semaines avant elle,
  jusqu'à la dernière de la grille ; en plus = semaines écoulées au-delà.
- **Âge maximal** : 130 ans, pour la date de naissance comme pour l'échéance.
- **Limitation des connexions** : 5 tentatives ratées en 5 minutes, compteur global et
  en mémoire (un seul utilisateur, donc pas de compteur par adresse ; remis à zéro au
  redémarrage). Conséquence assumée : si l'application est ouverte au réseau local,
  quelqu'un peut bloquer la connexion en ratant 5 essais toutes les 5 minutes.
- **Sessions** : cookie signé sans état côté serveur. La déconnexion efface le cookie
  du navigateur, mais une copie du cookie resterait valable 30 jours ; pour tout
  invalider, changer `MEMENTO_SECRET_KEY`.
- **Documentation d'API** : `/api/docs` et le schéma OpenAPI sont désactivés.
- **Ports** : l'application est publiée sur 8090 (8000 et 8080 étaient déjà pris sur la
  machine de développement) ; la base n'est pas publiée.
- **Tests du backend** : exécutés sur un vrai PostgreSQL, avec les vraies migrations
  (conteneur jetable `memento-test-db`, port 54329).
- **Relecture en contexte neuf** : huit remarques, toutes traitées (limitation des
  connexions contournable par une rafale de requêtes parallèles, ligne en trop pour une
  échéance tombant un anniversaire, décomptes incohérents après l'échéance, erreur 500
  sur des chemins statiques invalides, documentation d'API publique, âge cible arrondi
  à la réouverture des réglages, échéance Insee au-delà de 130 ans, tests qui
  recopiaient l'implémentation).

## Tranche 2 : statistiques et compteurs

- **Étés** : comptés par leur premier jour, le 21 juin (hémisphère nord). **Week-ends** :
  comptés par leur samedi. **Anniversaires** : ceux qui tombent après aujourd'hui,
  jusqu'à l'échéance incluse.
- **Pourcentage écoulé** : en jours (jours vécus sur jours entre la naissance et
  l'échéance), alors que celui de l'accueil est en semaines de grille.
- **Compteurs** : occurrences restantes = fréquence annuelle x jours restants / 365,25,
  arrondi à l'entier inférieur, jusqu'à la date de fin du compteur ou l'échéance, la
  première des deux.

## Tranche 3 : périodes et jalons

- **Couleurs** : sept clés de la charte (`moss`, `leaf`, `amber`, `ochre`, `brick`,
  `clay`, `stone`), identiques en clair et en sombre.
- **Chevauchement** : la période qui a commencé le plus tard recouvre les autres.
- **Période en cours** : dessinée jusqu'à la semaine courante ; si elle n'a pas encore
  commencé, sur sa seule première semaine.
- **Date de naissance** : elle ne peut pas être repoussée après la plus ancienne
  période ou le plus ancien jalon (réponse 409), sinon ils sortiraient de la grille.
- **Bornes** : périodes et jalons doivent tomber entre la naissance et les 130 ans.

## Tranche 4 : journal et rappel

- **Clé d'une entrée** : l'indice global de la semaine de vie. D'où le verrou : la date
  de naissance ne peut plus changer dès qu'une entrée existe (réponse 409).
- **Semaines futures** : on ne peut écrire que pour une semaine déjà commencée.
- **Série** : nombre de semaines renseignées d'affilée en remontant depuis la semaine en
  cours. Tant que la semaine en cours n'est pas renseignée, la série qui s'arrête à la
  semaine précédente compte encore ; elle n'est rompue qu'après une semaine entière
  sans entrée.
- **Rappel** : bandeau à l'accueil, dans l'application seulement (ni e-mail ni
  notification système, comme prévu dans la spec).
- **Journal en clair** : les notes ne sont pas chiffrées en base (choix de l'interview :
  mot de passe unique, sans chiffrement du journal).

## Tranche 5 : objectifs

- **Statuts** : `open`, `done` (tenu), `dropped` (abandonné). La date de clôture est
  posée au passage à `done` ou `dropped`, conservée si l'objectif clos est modifié,
  effacée s'il est rouvert.
- **En retard** : objectif encore ouvert dont la date cible est passée (pas le jour
  même).
- **Grille** : seuls les objectifs ouverts sont dessinés (losange ambre).
- **Taux de tenue** : objectifs tenus sur objectifs clos, calculé dans l'interface.
- **Date de naissance** : la garde de la tranche 3 couvre aussi les objectifs.

## Tranche 6 : citations et affiche

- **Citations** : 30 passages copiés depuis Wikisource par script et revérifiés sur les
  pages sources (aucune citation tapée de mémoire). Une citation par jour civil, en
  rotation.
- **Sénèque en anglais** : la seule traduction anglaise des Lettres disponible sur
  Wikisource est celle de Richard M. Gummere (1917-1925), mort en 1969 : domaine public
  aux États-Unis, mais pas en France avant 2040. Elle n'est pas embarquée. En anglais,
  la rotation ne contient donc que Marc Aurèle et Épictète (19 passages) ; en français,
  les trois auteurs (30 passages). *De brevitate vitae* est écarté pour la même raison
  (traduction Basore de 1932).
- **Numérotation** : le chapitre LI du Manuel d'Épictète (Guyau) correspond au
  chapitre L de la traduction de Long, qui fusionne deux chapitres.
- **Affiche** : SVG généré par le serveur, dimensionné en millimètres (A3 ou A4). Elle
  montre la grille et les périodes ; journal, jalons et objectifs n'y figurent pas.
  Le PDF passe par l'impression du navigateur (pas de dépendance de rendu côté
  serveur) : la page d'impression règle le format de papier et les marges.
- **Polices de l'affiche** : le SVG téléchargé référence Archivo et IBM Plex Mono sans
  les embarquer ; ouvert hors de l'application, il utilise les polices de repli si
  elles ne sont pas installées. L'impression depuis l'application utilise les bonnes.
- **Seconde relecture en contexte neuf** (tranches 2 à 6) : aucun écart sur les calculs
  de dates ni sur le contrôle d'accès. Corrigé : quatre erreurs 500 sur des entrées
  limites (fréquence de compteur inférieure à 0,01, caractère NUL dans un texte,
  identifiant hors plage entière, enregistrements simultanés d'une même semaine de
  journal, désormais en une seule instruction), semaines vécues incohérentes avec les
  jours vécus après l'échéance, éditeur de journal qui pouvait écraser une saisie en
  cours, erreurs de suppression silencieuses, message de verrou de la date de naissance
  qui oubliait les objectifs.
