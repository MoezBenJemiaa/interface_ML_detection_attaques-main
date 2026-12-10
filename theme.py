# Style de l'interface : pastel bleu très clair et lilas très clair.
import streamlit as st

BLEU, LILAS, ROSE = "#a9cdf2", "#cdb8f2", "#f2b8c9"   # couleurs des graphiques

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@500;700&family=Nunito:wght@400;600;700&display=swap');
html, body, [class*="css"], .stApp, p, label, span, div { font-family:'Nunito', sans-serif; }
.stApp { background:linear-gradient(160deg, #eef5ff 0%, #f4efff 100%); color:#4a4570; }
header[data-testid="stHeader"], #MainMenu, footer { visibility:hidden; height:0; }
.block-container { padding-top:1.6rem; max-width:1200px; }

/* En-tête */
.entete { display:flex; justify-content:space-between; align-items:center; padding:22px 30px;
          background:rgba(255,255,255,.7); border-radius:24px; box-shadow:0 8px 30px rgba(150,140,210,.15);
          margin-bottom:18px; }
.logo { font-family:'Quicksand'; font-weight:700; font-size:2.1rem; color:#6d5bb8; }
.slogan { font-size:1rem; color:#8a86ad; }
.pastille { padding:8px 16px; border-radius:999px; background:#e3efff; color:#4d74a8; font-weight:700; font-size:.85rem; }
.pastille.factice { background:#fff1cc; color:#9a7400; }

/* Titres des blocs */
.titre-carte { font-family:'Quicksand'; font-weight:700; font-size:1.25rem; color:#6d5bb8; margin:10px 0 8px; }

/* Carte résultat avec jauge circulaire */
.resultat { display:flex; gap:22px; align-items:center; padding:22px; border-radius:22px; margin-bottom:10px; }
.resultat.normal { background:#e3efff; }
.resultat.attaque { background:#efe6ff; border:2px solid #cdb8f2; }
.jauge { width:110px; height:110px; border-radius:50%; flex-shrink:0; display:grid; place-items:center;
         background:conic-gradient(var(--c) calc(var(--p) * 1%), rgba(255,255,255,.8) 0); }
.jauge span { width:80px; height:80px; border-radius:50%; background:white; display:grid; place-items:center;
              font-family:'Quicksand'; font-weight:700; font-size:1.3rem; color:#4a4570; }
.verdict-petit { font-size:.85rem; color:#8a86ad; text-transform:uppercase; letter-spacing:.08em; }
.verdict { font-family:'Quicksand'; font-weight:700; font-size:1.7rem; color:#4a4570; }

/* Chiffres clés */
.chiffres { display:flex; gap:14px; margin:6px 0 10px; }
.chiffre { flex:1; background:rgba(255,255,255,.75); border-radius:18px; padding:14px 18px; }
.chiffre b { display:block; font-family:'Quicksand'; font-size:2rem; color:#6d5bb8; }
.chiffre span { color:#8a86ad; font-size:.9rem; }
.chiffre.bleu { background:#e3efff; } .chiffre.lilas { background:#efe6ff; }
.astuce { background:rgba(255,255,255,.7); border-radius:18px; padding:30px; text-align:center; color:#8a86ad; }

/* Widgets */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-testid="stFileUploaderDropzone"]
    { background:rgba(255,255,255,.8) !important; border-radius:12px !important; }
[data-testid="stExpander"] { background:rgba(255,255,255,.6); border-radius:14px; }
"""

def appliquer_theme():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

def carte_resultat(resultat, proba, titre="Verdict"):
    """Carte HTML : jauge circulaire + verdict (normal ou type d'attaque)."""
    normal = resultat == "BENIGN"
    texte = "✅ Trafic normal" if normal else f"🚨 Attaque : {resultat}"
    couleur = BLEU if normal else LILAS
    return (f'<div class="resultat {"normal" if normal else "attaque"}">'
            f'<div class="jauge" style="--p:{proba*100:.0f};--c:{couleur}"><span>{proba:.0%}</span></div>'
            f'<div><div class="verdict-petit">{titre} · confiance</div><div class="verdict">{texte}</div></div></div>')
