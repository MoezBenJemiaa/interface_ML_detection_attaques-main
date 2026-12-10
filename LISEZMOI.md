# NetGuard : lancer la démo dans VS Code

## Contenu du dossier `netguard`
| Fichier | Rôle |
|---|---|
| `app.py` | l'application (tout le code, commenté) |
| `theme.py` | le style : polices, couleurs pastel, jauge |
| `.streamlit/config.toml` | couleur des curseurs et boutons (dossier caché, ne pas le supprimer) |
| `exemple_flux.csv` | 372 vrais flux tirés du jeu de test (30 par classe au plus), avec leur `Label` |
| `modeles/` | les deux modèles XGBoost : `binary_model.json` et `attack_model.json` |
| `requirements.txt` | la liste des bibliothèques à installer |

## Étape 1 : installer Python (une seule fois)
- **Windows** : télécharger Python 3.12 sur https://www.python.org/downloads/ .
  Pendant l'installation, **cocher « Add python.exe to PATH »**, puis cliquer sur « Install Now ».
- **Mac** : télécharger Python 3.12 sur le même site et l'installer.

Dans VS Code, installer aussi l'extension **Python** (de Microsoft) : icône des carrés à gauche, chercher « Python ».

## Étape 2 : ouvrir le dossier dans VS Code
1. Décompresser `netguard.zip`.
2. Dans VS Code : **Fichier > Ouvrir le dossier…** et choisir le dossier `netguard`.
3. Ouvrir un terminal : **Terminal > Nouveau terminal**. Il s'ouvre directement dans le dossier `netguard`.

## Étape 3 : créer un environnement virtuel (une seule fois)
Taper dans le terminal :

**Windows**
```
python -m venv .venv
.venv\Scripts\activate
```
**Mac**
```
python3 -m venv .venv
source .venv/bin/activate
```
`(.venv)` apparaît au début de la ligne : c'est bon.

> Windows : si un message parle de « l'exécution de scripts est désactivée », taper
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, répondre `O`, puis refaire `.venv\Scripts\activate`.

## Étape 4 : installer les bibliothèques (une seule fois)
```
pip install -r requirements.txt
```
Ça prend 1 à 3 minutes.

## Étape 5 : lancer l'application
```
streamlit run app.py
```
Le navigateur s'ouvre tout seul sur **http://localhost:8501**. Sinon, copier ce lien dans le navigateur.
À la première ouverture, Streamlit peut demander un e-mail : appuyer simplement sur **Entrée**.

Pour arrêter : cliquer dans le terminal et faire **Ctrl + C**.

**Les fois suivantes**, il suffit de faire : ouvrir le dossier dans VS Code, nouveau terminal,
activer l'environnement (étape 3, 2e ligne seulement), puis `streamlit run app.py`.

## Étape 6 : les modèles utilisés
L'app charge les deux modèles XGBoost enregistrés à la fin des notebooks :
```python
xgb.save_model("/kaggle/working/binary_model.json")        # notebook classification-binaire
xgb_model.save_model("/kaggle/working/attack_model.json")  # notebook attack-classification
```
Ils sont dans `netguard/modeles/`. Pour les mettre à jour, remplacer ces deux fichiers (mêmes noms) et relancer l'app.

Ce que l'app suppose (comme dans les notebooks) :
- les 69 colonnes de `cleaned.csv` (tout sauf `Label` et `Attack_Status`), valeurs brutes, sans scaler ;
- modèle binaire : 0 = `BENIGN`, 1 = `MALICIOUS` ;
- modèle d'attaques : classes 0 à 13 dans l'ordre du `LabelEncoder` (0 Bot, 1 DDoS, … 13 Web Attack – XSS).

Si `attack_model.json` manque, l'app détecte les attaques sans donner leur type.

## Problèmes fréquents
| Message | Solution |
|---|---|
| `python n'est pas reconnu` | réinstaller Python en cochant « Add python.exe to PATH », puis redémarrer VS Code |
| `streamlit n'est pas reconnu` | l'environnement n'est pas activé : refaire l'étape 3 (2e ligne) |
| Couleurs des curseurs rouges | le terminal n'est pas dans le dossier `netguard` : rouvrir le dossier (étape 2) |
| Polices différentes | pas d'internet : les polices se chargent en ligne, l'app marche quand même |
