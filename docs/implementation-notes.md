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
- **Décompte** : la semaine en cours n'est ni vécue ni restante. Vécues = semaines
  complètes avant elle ; restantes = de la suivante à celle de l'échéance, incluse.
- **Âge maximal** : 130 ans, pour la date de naissance comme pour l'échéance.
- **Limitation des connexions** : 5 échecs en 5 minutes, compteur global et en mémoire
  (un seul utilisateur, donc pas de compteur par adresse ; remis à zéro au redémarrage).
- **Ports** : l'application est publiée sur 8090 (8000 et 8080 étaient déjà pris sur la
  machine de développement) ; la base n'est pas publiée.
- **Tests du backend** : exécutés sur un vrai PostgreSQL, avec les vraies migrations
  (conteneur jetable `memento-test-db`, port 54329).
