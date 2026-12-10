
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # évite une erreur mémoire d'OpenBLAS sous Windows

import numpy as np
import pandas as pd
import streamlit as st
import altair as alt
from xgboost import XGBClassifier
from theme import appliquer_theme, carte_resultat, LILAS, BLEU, ROSE   # style de l'interface

DOSSIER = os.path.join(os.path.dirname(__file__), "modeles")
EXEMPLE = os.path.join(os.path.dirname(__file__), "exemple_flux.csv")

# Les 69 colonnes d'entrée (cleaned.csv sans Label ni Attack_Status), dans l'ordre des modèles
COLONNES = [
    "Source Port", "Destination Port", "Protocol", "Flow Duration", "Total Fwd Packets",
    "Total Backward Packets", "Total Length of Fwd Packets", "Total Length of Bwd Packets",
    "Fwd Packet Length Max", "Fwd Packet Length Min", "Fwd Packet Length Mean",
    "Fwd Packet Length Std", "Bwd Packet Length Max", "Bwd Packet Length Min",
    "Bwd Packet Length Mean", "Bwd Packet Length Std", "Flow Bytes/s", "Flow Packets/s",
    "Flow IAT Mean", "Flow IAT Std", "Flow IAT Max", "Flow IAT Min", "Fwd IAT Total",
    "Fwd IAT Mean", "Fwd IAT Std", "Fwd IAT Max", "Fwd IAT Min", "Bwd IAT Total",
    "Bwd IAT Mean", "Bwd IAT Std", "Bwd IAT Max", "Bwd IAT Min", "Fwd PSH Flags",
    "Fwd URG Flags", "Fwd Header Length", "Bwd Header Length", "Fwd Packets/s",
    "Bwd Packets/s", "Min Packet Length", "Max Packet Length", "Packet Length Mean",
    "Packet Length Std", "Packet Length Variance", "FIN Flag Count", "SYN Flag Count",
    "RST Flag Count", "PSH Flag Count", "ACK Flag Count", "URG Flag Count", "CWE Flag Count",
    "ECE Flag Count", "Down/Up Ratio", "Average Packet Size", "Avg Fwd Segment Size",
    "Avg Bwd Segment Size", "Subflow Fwd Bytes", "Subflow Bwd Bytes", "Init_Win_bytes_forward",
    "Init_Win_bytes_backward", "act_data_pkt_fwd", "min_seg_size_forward", "Active Mean",
    "Active Std", "Active Max", "Active Min", "Idle Mean", "Idle Std", "Idle Max", "Idle Min",
]

# Correspondance du LabelEncoder du notebook attack-classification (classes 0 à 13)
ATTAQUES = [
    "Bot", "DDoS", "DoS GoldenEye", "DoS Hulk", "DoS Slowhttptest", "DoS slowloris",
    "FTP-Patator", "Heartbleed", "Infiltration", "PortScan", "SSH-Patator",
    "Web Attack – Brute Force", "Web Attack – Sql Injection", "Web Attack – XSS",
]


# ---------- Chargement des modèles (format JSON de XGBoost) ----------
def charger(nom):
    """Charge modeles/<nom> s'il existe, sinon renvoie None."""
    chemin = os.path.join(DOSSIER, nom)
    if not os.path.exists(chemin):
        return None
    modele = XGBClassifier()
    modele.load_model(chemin)
    return modele

@st.cache_resource
def charger_modeles():
    return {"binaire": charger("binary_model.json"), "attaques": charger("attack_model.json")}


# ---------- Prédiction en cascade ----------
def predire(df, M, seuil=0.5):
    X = df.reindex(columns=COLONNES, fill_value=0).astype(float)   # bonnes colonnes, bon ordre

    # Étape 1 : normal ou attaque (LabelEncoder du notebook : BENIGN = 0, MALICIOUS = 1)
    p1 = M["binaire"].predict_proba(X)[:, 1]
    res = pd.DataFrame({"Proba attaque": p1}, index=df.index)
    res["Étape 1"] = np.where(p1 >= seuil, "MALICIOUS", "BENIGN")

    # Étape 2 : type d'attaque, seulement pour les flux MALICIOUS
    res["Type d'attaque"], res["Proba type"] = "-", np.nan
    att = (res["Étape 1"] == "MALICIOUS").values
    p2 = None
    if att.any() and M["attaques"] is not None:
        p2 = M["attaques"].predict_proba(X[att])
        res.loc[att, "Type d'attaque"] = np.array(ATTAQUES)[p2.argmax(axis=1)]
        res.loc[att, "Proba type"] = p2.max(axis=1)

    # Résultat final unique : "BENIGN", le type d'attaque, ou "MALICIOUS" si le modèle 2 manque
    if M["attaques"] is None:
        res["Résultat"] = res["Étape 1"]
        res["Probabilité"] = np.where(att, p1, 1 - p1)
    else:
        res["Résultat"] = np.where(att, res["Type d'attaque"], "BENIGN")
        res["Probabilité"] = np.where(att, p1 * res["Proba type"], 1 - p1)
    return res, p2


def lire_csv(fichier):
    df = pd.read_csv(fichier, nrows=50_000)               # limite pour rester rapide
    df.columns = df.columns.str.strip()
    if "Label" in df.columns:                          # "Web Attack \x96 XSS" -> "Web Attack – XSS"
        df["Label"] = df["Label"].astype(str).str.replace("\x96", "–").str.strip()
    return df


def graphe_probas(probas):
    """Barres horizontales arrondies : probabilité de chaque classe."""
    d = pd.DataFrame({"Classe": list(probas), "Probabilité": list(probas.values())}).nlargest(6, "Probabilité")
    return alt.Chart(d).mark_bar(cornerRadius=8, height=22).encode(
        x=alt.X("Probabilité:Q", axis=alt.Axis(format="%", grid=False), scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("Classe:N", sort="-x", title=None),
        color=alt.condition(alt.datum.Classe == "BENIGN", alt.value(BLEU), alt.value(LILAS)),
        tooltip=["Classe", alt.Tooltip("Probabilité:Q", format=".1%")],
    ).properties(height=230).configure_view(stroke=None)


# =================== Interface ===================
st.set_page_config(page_title="NetGuard · Détection d'intrusions", page_icon="🛡️", layout="wide")
appliquer_theme()
M = charger_modeles()

# ---------- En-tête ----------
if M["binaire"] is None:
    pastille, classe_pastille = "Modèle manquant", "factice"
elif M["attaques"] is None:
    pastille, classe_pastille = "XGBoost binaire seul", "factice"
else:
    pastille, classe_pastille = "XGBoost binaire + XGBoost 14 attaques", ""
st.markdown(f"""<div class="entete">
<div><div class="logo">🛡️ NetGuard</div>
<div class="slogan">Détection d'intrusions réseau · CICIDS2017</div></div>
<div class="pastille {classe_pastille}">{pastille}</div>
</div>""", unsafe_allow_html=True)

if M["binaire"] is None:
    st.error("Le fichier `modeles/binary_model.json` est introuvable. "
             "Copiez-y le modèle enregistré à la fin du notebook classification-binaire.")
    st.stop()
if M["attaques"] is None:
    st.warning("`modeles/attack_model.json` est introuvable : les attaques sont détectées "
               "mais leur type n'est pas identifié.")

# ---------- Barre de navigation + seuil ----------
nav, reglage = st.columns([3, 2], vertical_alignment="center")
mode = nav.segmented_control("Mode", ["🧪 Tester un flux", "📂 Analyser un fichier"],
                             default="🧪 Tester un flux", label_visibility="collapsed")
seuil = reglage.slider("Seuil de détection d'attaque", 0.1, 0.9, 0.5, 0.05,
                       help="Un flux est une attaque si sa probabilité d'attaque dépasse ce seuil.")

# ================= Mode 1 : tester un flux =================
if mode == "🧪 Tester un flux":
    gauche, droite = st.columns([5, 6], gap="large")

    with gauche:
        st.markdown('<div class="titre-carte">Décrire le flux</div>', unsafe_allow_html=True)
        source = st.file_uploader("Fichier de flux (mêmes colonnes que cleaned.csv)", type="csv", key="source_flux")
        base = lire_csv(source if source is not None else EXEMPLE)
        if "Label" in base.columns:
            noms = [f"Flux n° {i} · {base.loc[i, 'Label']}" for i in base.index]
        else:
            noms = [f"Flux n° {i}" for i in base.index]
        i = st.selectbox("Flux de départ", base.index, format_func=lambda k: noms[k])
        st.caption("Les 69 valeurs envoyées au modèle. Double-cliquez sur une valeur pour la modifier.")
        valeurs = base.reindex(columns=COLONNES, fill_value=0).loc[i].astype(float)
        edite = st.data_editor(valeurs.rename("Valeur").to_frame(), width="stretch", height=380,
                               disabled=False, key=f"editeur_{i}")

    # Prédiction automatique à chaque changement (pas besoin de bouton)
    flux = pd.DataFrame([edite["Valeur"].values], columns=COLONNES)
    res, p2 = predire(flux, M, seuil)
    r = res.iloc[0]

    with droite:
        st.markdown('<div class="titre-carte">Verdict du modèle</div>', unsafe_allow_html=True)
        st.markdown(carte_resultat(r["Résultat"], r["Probabilité"]), unsafe_allow_html=True)
        if "Label" in base.columns:
            st.caption(f"Vrai label dans le fichier : **{base.loc[i, 'Label']}**")
        p_att = r["Proba attaque"]
        probas = {"BENIGN": 1 - p_att}
        if p2 is not None:
            probas.update({c: p_att * p for c, p in zip(ATTAQUES, p2[0])})
        elif M["attaques"] is None:
            probas["MALICIOUS"] = p_att
        st.altair_chart(graphe_probas(probas), width="stretch")
        with st.expander("Comment le modèle décide ?"):
            st.markdown(
                "1. **XGBoost binaire** : décide si le flux est normal (`BENIGN`) ou une attaque (`MALICIOUS`). "
                "Sur le jeu de test : accuracy 99,93 %, précision 0,9966, rappel 0,9996, Macro F1 0,9988.\n"
                "2. **XGBoost multiclasse** : si c'est une attaque, il choisit parmi les 14 types d'attaques. "
                "Sur le jeu de test : accuracy 99,93 %, précision macro 0,9728, rappel macro 0,9405, Macro F1 0,9534.")

# ================= Mode 2 : analyser un fichier =================
else:
    haut_g, haut_d = st.columns([2, 3], gap="large")
    with haut_g:
        st.markdown('<div class="titre-carte">Fichier de flux</div>', unsafe_allow_html=True)
        fichier = st.file_uploader("CSV avec les mêmes colonnes que cleaned.csv", type="csv")
        exemple = st.toggle("Utiliser le fichier d'exemple", value=True)
        if fichier is None and exemple:
            fichier = EXEMPLE

    if fichier is None:
        haut_d.info("Ajoutez un fichier CSV pour lancer l'analyse.")
        st.stop()

    df = lire_csv(fichier)
    manquantes = [c for c in COLONNES if c not in df.columns]
    if manquantes:
        haut_g.warning(f"{len(manquantes)} colonne(s) absente(s), remplacée(s) par 0 : {', '.join(manquantes)}")
    res, _ = predire(df, M, seuil)
    tableau = res[["Résultat", "Probabilité"]].copy()
    if "Label" in df.columns:                              # vraie classe, si disponible
        tableau.insert(0, "Vrai label", df["Label"].values)

    with haut_d:
        n, n_att = len(res), int((res["Étape 1"] == "MALICIOUS").sum())
        st.markdown(f"""<div class="chiffres">
<div class="chiffre"><b>{n}</b><span>flux analysés</span></div>
<div class="chiffre bleu"><b>{n - n_att}</b><span>trafic normal</span></div>
<div class="chiffre lilas"><b>{n_att}</b><span>attaques</span></div>
</div>""", unsafe_allow_html=True)
        # Anneau : répartition des résultats
        rep = res["Résultat"].value_counts().reset_index()
        rep.columns = ["Classe", "Nombre"]
        anneau = alt.Chart(rep).mark_arc(innerRadius=55, cornerRadius=6).encode(
            theta="Nombre:Q", tooltip=["Classe", "Nombre"],
            color=alt.Color("Classe:N", scale=alt.Scale(range=[BLEU, LILAS, ROSE, "#cfe8e0", "#f6e3b4", "#d9d2f7"]),
                            legend=alt.Legend(orient="right", title=None)),
        ).properties(height=210)
        st.altair_chart(anneau, width="stretch")

    st.markdown('<div class="titre-carte">Détail des flux</div>', unsafe_allow_html=True)
    choix = st.pills("Filtrer par résultat", sorted(res["Résultat"].unique()), selection_mode="multi")
    vue = tableau[tableau["Résultat"].isin(choix)] if choix else tableau
    t_g, t_d = st.columns([3, 2], gap="large")
    selection = t_g.dataframe(vue.style.format({"Probabilité": "{:.0%}"}), width="stretch",
                              on_select="rerun", selection_mode="single-row")
    t_g.download_button("⬇️ Télécharger les prédictions", tableau.to_csv(index=False).encode(), "predictions.csv")

    # Clic sur une ligne -> détail du flux
    with t_d:
        lignes = selection.selection.rows
        if lignes:
            i = vue.index[lignes[0]]
            st.markdown(carte_resultat(res.loc[i, "Résultat"], res.loc[i, "Probabilité"], f"Flux n° {i}"),
                        unsafe_allow_html=True)
            st.dataframe(df.reindex(columns=COLONNES, fill_value=0).loc[i].rename("Valeur"),
                         width="stretch", height=320)
        else:
            st.markdown('<div class="astuce">👈 Cliquez sur une ligne du tableau pour voir le détail du flux.</div>',
                        unsafe_allow_html=True)
