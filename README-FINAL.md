# Notre Décembre — DEV 43, livraison finale candidate

Cette archive est une copie de la DEV 42. Aucune opération GitHub, Vercel, Supabase ou Resend distante n'a été exécutée. Les 24 cadeaux et leurs formats de sauvegarde sont conservés. Aucun SQL de migration requis. Ne pas importer les anciens fichiers SQL de création de données. Le site et les données de production sont distincts : la préproduction utilise la même base.

## Nouveautés
- Club des Deux : bouton « Envoyer directement » dans le mode réel, confirmation explicite, destinataire déterminé côté serveur, refus des aperçus et des comptes inconnus, historique sans doublon par date et jeu. Export ICS et messagerie classique toujours disponibles.
- `api/invite.js` : contrôle de session, rôle et UUID autorisés, accès au cadeau 04, date et nom du jeu validés, clé Resend uniquement côté serveur. Les réponses et erreurs ne divulguent pas la configuration. Pas de nouvelle table. Clé d'idempotence stable par expéditeur/date/jeu (fenêtre Resend de 24 h, pas de quota persistant). Le succès signifie accepté par le prestataire, pas livré dans la boîte du destinataire.
- `maintenance/audit.sql` : contrôles de structure et permissions sans écrire ni lire les mots secrets, les lettres, les podiums ou les adresses.
- `.idea` et caches Python ignorés. Le build public reste identique à DEV 42, les templates de cadeaux ne sont pas publiés comme fichiers statiques.

## 1 — Sauvegarde avant publication
- Garder le ZIP DEV 42 et le commit correspondant dans Git privé. Ne jamais déposer une sauvegarde SQL, des photos ou des fichiers .env dans Git.
- Supabase : suivre https://supabase.com/docs/guides/platform/backups et https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore pour exporter une sauvegarde logique via CLI si le projet est Free. Vérifier la commande actuelle avec `supabase db dump --help`, sélectionner explicitement le bon projet et conserver les fichiers dans un emplacement privé. Ne pas restaurer sur la production pour tester.
- Télécharger séparément les fichiers du bucket privé `advent-media`, avec les chemins intacts. Les sauvegardes de base ne contiennent pas les fichiers de stockage. Conserver les médias et les exports de façon protégée, car ils contiennent des données personnelles.
- L'audit SQL est facultatif pour la nouvelle version, mais recommandé avant de déclarer les autorisations intégralement vérifiées. Il ne constitue pas une sauvegarde ni un test fonctionnel de RLS.

## 2 — Installation (branche de préproduction)
Depuis le dépôt existant, vérifier `git status` (propre). Depuis `dev42`, `git pull --ff-only origin dev42` puis `git switch -c dev43`. Si une branche dev43 existe déjà, ne pas l'écraser : vérifier son contenu avant de la réutiliser. Adapter le nom du dossier de l'archive extraite :

```sh
rsync -av --exclude='.git/' --exclude='.env*' --exclude='public/' --exclude='node_modules/' --exclude='.idea/' ../notre-decembre-dev-43-final/ ./
git status --short
git diff --stat
node --test tests/*.test.cjs
# si les tests sont OK et les fichiers attendus :
git add .
git diff --cached --stat
git commit -m "DEV 43 - Finalisation du Club et maintenance"
git push -u origin dev43
```

Ne pas utiliser --delete : les changements de DEV43 n'exigent aucune suppression de fichiers suivis de DEV42. `public/` est généré par `node scripts/build.cjs`. Vérifier que Vercel utilise le build et outputDirectory de vercel.json. En Preview, vérifier connexion, cadeaux déjà ouverts, podium, accès direct refusé aux HTML privés, et Club. Ne pas saisir de fausses réponses dans le compte Camille. Les tests fonctionnels en Preview ne sont pas isolés de la production.

## 3 — Configurer l'envoi direct (optionnel)
Le site reste utilisable sans ce service : « Préparer le mail » et `.ics` sont conservés. Pour l'activer, créer un compte Resend, vérifier un domaine d'expédition auquel tu as accès (https://resend.com/docs/dashboard/domains/introduction), créer une clé API limitée à l'envoi, et renseigner ces six variables dans Vercel > Settings > Environment Variables (pas dans le dépôt, ni dans le navigateur, ni dans le chat) :

| Variable | Valeur |
| --- | --- |
| RESEND_API_KEY | clé API d'envoi Resend |
| ND_MAIL_FROM | Notre Décembre <adresse du domaine vérifié> |
| ND_ADMIN_ID | UUID du compte admin |
| ND_PLAYER_ID | UUID du compte joueur |
| ND_ADMIN_EMAIL | véritable adresse du compte admin |
| ND_PLAYER_EMAIL | véritable adresse du compte joueur |

Pour trouver les UUID : exécuter en SQL Editor `SELECT role, user_id FROM advent_private.profiles ORDER BY role;` et recopier localement les deux valeurs dans Vercel. Ne pas publier ces informations. Les deux destinataires sont fixés par cette configuration. Configurer l'environnement Production et, uniquement si un véritable envoi de test est souhaité, Preview. Redéployer pour que les variables prennent effet. Tester avec une véritable soirée voulue, jamais avec un email de test envoyé à Camille sans l'avoir prévu. En cas d'erreur, utiliser la messagerie classique. Les quotas, le coût et la délivrabilité dépendent du fournisseur. Aucun secret ou adresse privée n'est dans le ZIP.

## 4 — Publication définitive
Une fois Preview Ready et contrôlé, avec accord de publication, `git switch main`, `git pull --ff-only origin main`, `git merge --ff-only dev43`, puis `git push origin main`. En cas de divergence ou de conflit, arrêter, ne pas forcer. Attendre Ready dans Vercel et tester le domaine officiel. Vérifier notamment le podium enregistré et un cadeau déjà ouvert, sans réinitialiser les données. Ne jamais supprimer le projet Supabase.

## 5 — Restreindre les anciennes versions
Dans Vercel > Settings > Deployment Protection, choisir Standard Protection avec Vercel Authentication (pas All Deployments : le domaine officiel doit rester accessible à Camille). Vérifier que les anciennes URLs générées DEV39 ne donnent plus le HTML privé sans authentification Vercel, par exemple en navigation privée. Vérifier aussi que le domaine officiel continue à afficher la connexion Notre Décembre. Les anciennes URLs/alias éventuellement exclus de la protection doivent être restreints séparément ou les anciens déploiements supprimés seulement après validation du nouveau et sauvegarde des sources; supprimer un déploiement retire la possibilité d'Instant Rollback sur celui-ci. Le dépôt Git doit rester privé. Une protection actuelle ne peut pas retirer des copies déjà téléchargées.
Docs : https://vercel.com/docs/deployment-protection et https://vercel.com/docs/deployments/managing-deployments .

## 6 — Dernier contenu et maintenance 2027
- Renseigner le lien HTTPS du livre dans l'atelier du cadeau 24, puis enregistrer et publier au moment choisi. Ne pas remplacer le lien par un exemple fictif. Le site du livre doit avoir ses propres contrôles d'accès s'il contient des données privées.
- Vérifier le statut de publication des cadeaux au fil des dates prévues. Ne pas changer les dates de l'Oracle/capsule pour les tester en production. Conserver les comptes Supabase et le projet actif en 2027, surveiller la mise en pause, les quotas et les mails de récupération. Tester les exports régulièrement. Pour les conflits de sauvegarde, conserver une copie des changements avant réouverture.
- Retour arrière : garder une version DEV42 protégée disponible. Si besoin, rétablir le dernier déploiement protégé validé plutôt que la DEV39 non protégée. Ne restaurer une base que dans un projet séparé avant toute décision de récupération.

## Tests et limites
`node --test tests/*.test.cjs` (15 tests serveur, appels externes simulés) ; `python tests/standalone_browser.py` et `python tests/invite_browser.py` (Chromium, Playwright ; scénarios isolés sans réseau). Le pont d'envoi de l'interface est simulé. Les fonctions RPC de la base réelle ont été déclarées présentes par l'utilisateur lors de l'audit précédent. La DEV42 est validée en Preview par l'utilisateur. La DEV43 n'est pas déployée ni testée sur les comptes réels ; aucun courriel n'a été envoyé et aucun backup distant n'a été créé. Vérifier le compte joueur non autorisé, les sauvegardes en conditions réelles et la restriction des URLs anciennes. Pas d'audit de sécurité exhaustif, pas de garantie de disponibilité des images tiers ni de la livraison d'un mail. L'envoi direct est inactif tant que les six variables ne sont pas renseignées.
