# Lancer NetGuard (à chaque ouverture)

L'installation est déjà faite (Python 3.12 et bibliothèques dans `.venv`).
À chaque fois, il suffit de suivre ces 4 étapes.

```
 ┌───────────────────────────┐
 │ 1. Ouvrir le bon dossier   │  VS Code > Fichier > Ouvrir le dossier…
 │    netguard\netguard       │  (celui qui contient app.py)
 └─────────────┬─────────────┘
               ▼
 ┌───────────────────────────┐
 │ 2. Ouvrir un terminal      │  Terminal > Nouveau terminal
 └─────────────┬─────────────┘
               ▼
 ┌───────────────────────────┐
 │ 3. Activer l'environnement │  .venv\Scripts\activate
 │    → (.venv) apparaît      │
 └─────────────┬─────────────┘
               ▼
 ┌───────────────────────────┐
 │ 4. Lancer l'application    │  streamlit run app.py
 │    → http://localhost:8501 │
 └───────────────────────────┘
```

## Étape 1 : ouvrir le bon dossier
Dans VS Code : **Fichier > Ouvrir le dossier…** et choisir le dossier `netguard` **qui contient `app.py`**
(chemin : `Downloads\netguard\netguard`).

## Étape 2 : ouvrir un terminal
**Terminal > Nouveau terminal**. Vérifier que la ligne se termine bien par le dossier intérieur :
```
PS C:\Users\BEN ZAIED\Downloads\netguard\netguard>
```
Si elle se termine par `...\Downloads\netguard>` (un seul `netguard`), taper d'abord :
```
cd netguard
```

## Étape 3 : activer l'environnement
```
.venv\Scripts\activate
```
`(.venv)` doit apparaître au début de la ligne :
```
(.venv) PS C:\Users\BEN ZAIED\Downloads\netguard\netguard>
```

## Étape 4 : lancer l'application
```
streamlit run app.py
```
Le navigateur s'ouvre sur **http://localhost:8501**. Sinon, copier ce lien dans le navigateur.

## Arrêter l'application
Cliquer dans le terminal puis **Ctrl + C**.

## Si ça ne marche pas
| Message | Cause | Solution |
|---|---|---|
| `Le module « .venv » n'a pas pu être chargé` | le terminal est dans le mauvais dossier | `cd netguard`, puis refaire l'étape 3 |
| `streamlit n'est pas reconnu` | l'environnement n'est pas activé | refaire l'étape 3 |
| `l'exécution de scripts est désactivée` | sécurité Windows | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, répondre `O`, refaire l'étape 3 |
| Le port 8501 est déjà utilisé | l'app tourne déjà dans un autre terminal | fermer l'autre terminal (Ctrl + C) ou ouvrir le lien déjà affiché |
