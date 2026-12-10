# Elaia Impact

Site web statique d’Elaia Impact.

Ouvrir `index.html` pour prévisualiser le site. Aucun build n’est nécessaire.

## Publier depuis GitHub

La personne qui publie doit avoir un accès **Write** au dépôt. Une fois les modifications sur `main`, aller dans **Actions → Publier sur Infomaniak → Run workflow** et sélectionner `main`. Le workflow transfère les fichiers du site et vérifie qu’ils sont accessibles en HTTPS.

### Configuration initiale

1. Dans le [Manager Infomaniak](https://manager.infomaniak.com/), créer un compte FTP dédié à l’hébergement du site et relever le nom d’hôte indiqué dans ses paramètres.
2. Dans [Settings → Environments](https://github.com/mvaivre/elaia-impact/settings/environments), configurer l’environnement `production`. Dans **Deployment branches and tags**, sélectionner **Selected branches and tags** et autoriser la branche `main`.
3. Ajouter à `production` la variable `FTP_HOST` (le nom d’hôte Infomaniak, sans `ftp://`) et les secrets `FTP_USERNAME` et `FTP_PASSWORD`. Si le dossier qui contient `index.html` diffère du dossier de connexion FTP, ajouter la variable `FTP_DIRECTORY` avec le chemin de ce dossier.

Sur l’offre Starter, le FTP utilise le port 21 sans chiffrement. GitHub protège les secrets stockés dans l’environnement, mais le compte FTP et les fichiers transitent en clair jusqu’à Infomaniak. Utiliser un mot de passe dédié à ce compte.

Le [Web FTP d’Infomaniak](https://www.infomaniak.com/fr/support/faq/1130/acceder-rapidement-au-serveur-web-ftp) permet aussi de publier depuis le Manager. Déposer `styles.css`, le dossier `assets/` et les pages `.html` (en dernier `index.html`) dans le dossier public du site.
