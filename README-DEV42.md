# Notre Décembre — DEV 42 (préproduction)

## Tester sans déployer
Décompresser dans un dossier séparé. Depuis ce dossier : `python3 -m http.server 8003`, puis ouvrir `http://localhost:8003`. Le mode local sert les fichiers HTML directement ; il ne valide pas leur protection sur Vercel. Utiliser uniquement l'atelier et les aperçus si l'on ne souhaite pas écrire dans Supabase. Les véritables actions d'administration (publication, podium, URL du livre) restent des actions réelles.

## Déploiement ultérieur (non exécuté)
Ne pas copier directement sur main : Vercel déclencherait un déploiement. Créer une branche de préproduction et vérifier le déploiement Preview. Le fichier `vercel.json` fixe le build `node scripts/build.cjs` et la sortie `public`. Ne pas modifier ces paramètres pour servir la racine. Le dépôt doit rester privé. Les 22 templates HTML de cadeaux restent à la racine pour le développement local mais sont inclus dans la fonction serveur et exclus de la sortie publique. Le serveur POST `/api/gift` utilise le JWT de l'utilisateur (pas de clé secrète) et contrôle le profil et l'accès au cadeau avec les RPC existantes ; les réponses sont non mises en cache. Vérifier en Preview que `/club.html`, `/oracle.html` et `/capsule.html` renvoient 404 sans authentification, que `/api/gift` refuse GET, que les aperçus et les cadeaux déverrouillés fonctionnent avec les deux rôles. Les anciennes URLs de déploiement ne sont pas protégées rétroactivement ; les restreindre séparément si nécessaire. N'envoyer aucun média privé dans GitHub.

## Changements
- 22 templates non inclus dans le dossier public construit ; accès contrôlé côté fonction Vercel, prévisualisation admin et lecture joueur conditionnées à leurs droits.
- 59 scénarios Unlock! (45 en boîtes, 14 courts), import individuel ou par collection, pas de suppression ni d'écrasement des anciens résultats. Sélection non exhaustive, titres d'après Space Cowboys : https://www.spacecowboys-games.com/fr/game/unlock/ et https://www.spacecowboys-games.com/fr/game/unlock-short-adventures/ .
- Couvertures existantes restaurées après chargement du Club ; liens tiers non contrôlés individuellement, repli sur le titre.
- Carte OpenStreetMap facultative sur Travel Wrapped, fond Natural Earth conservé, attribution visible ; pas de préchargement hors fenêtre, trajets schématiques. Un fond en ligne peut être indisponible. Politique : https://operations.osmfoundation.org/policies/tiles/ .
- Indicateur d'écritures en attente de Camille Wrapped et de la capsule, bouton de réessai de sauvegarde de la capsule. Aucun changement de schéma SQL ou de clé de sauvegarde.
- Agenda .ics et mailto conservés. Envoi d'e-mail autonome non activé : service et expéditeur à configurer côté serveur.

## Tests
`node --test tests/access.test.cjs` : tests de la fonction d'accès avec réponses Supabase simulées. `python tests/standalone_browser.py` : test Chromium des interactions Club et carte sans réseau (Playwright et Chromium requis). `python tests/browser.py` : scénario d'intégration HTTPS simulée ; navigation bloquée par la politique de l'environnement de développement, non validé. Ce dernier test utilise uniquement des données fictives. Les tests distants, l'intégration Vercel réelle et la synchronisation réelle des comptes restent nécessaires.

Aucune modification GitHub/Vercel/Supabase ni publication effectuée. Pas de nouveau SQL obligatoire pour cette version. Audit précédent des 14 RPC confirmé par l'utilisateur, pas de nouvelle vérification distante. Les anciens formats de sauvegarde sont maintenus, mais aucune garantie de migration n'est donnée avant essais réels en préproduction.
