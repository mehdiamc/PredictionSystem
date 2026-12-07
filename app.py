"""
Application Web Streamlit — Prédiction des Performances Académiques (PFA EMSI 2025/2026)
Auteur : Amchich El mehdi (DSIC 5) | Encadrante : Mme FARIS SOPHIA
"""

import os
import json
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from src.inference import (
    predict_student_performance,
    load_model_and_metadata,
    NUMERIC_BOUNDS,
    CATEGORICAL_ALLOWED,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
FIGURES_DIR = os.path.join(REPORTS_DIR, "figures")

st.set_page_config(
    page_title="PFA EMSI — Prédiction des Performances Académiques",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_cleaned_data(subject: str = "mat") -> pd.DataFrame:
    path = os.path.join(PROCESSED_DIR, f"student_{subject}_cleaned.csv")
    return pd.read_csv(path)


@st.cache_data
def load_comparison_table() -> pd.DataFrame:
    path = os.path.join(REPORTS_DIR, "comparatif_modeles.csv")
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


@st.cache_resource
def get_cached_metadata() -> dict:
    _, meta = load_model_and_metadata("early", models_dir=MODELS_DIR)
    return meta


def render_ethical_notice() -> None:
    st.info(
        "**Avertissement déontologique et indicatif :** Les prédictions générées par cette application "
        "sont **strictement indicatives**. Elles ont pour unique objectif d'explorer les possibilités et "
        "les limites des modèles de Machine Learning et d'aider au repérage précoce pour le tutorat. "
        "Elles ne doivent en aucun cas être utilisées pour évaluer, classer ou orienter de vrais étudiants.",
        icon="⚠️",
    )


def apply_app_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --navy: #10243a;
            --navy-soft: #1b3853;
            --turquoise: #0e9f9a;
            --turquoise-dark: #087c78;
            --ink: #1d2b3a;
            --muted: #64748b;
            --line: #e2e8f0;
            --surface: #ffffff;
            --canvas: #f5f8fb;
        }

        body, .stApp {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp, [data-testid="stAppViewContainer"] {
            background: var(--canvas);
            color: var(--ink);
        }
        [data-testid="stHeader"] {
            background: rgba(245, 248, 251, 0.92);
        }
        [data-testid="stSidebar"] {
            background: var(--navy);
            border-right: 1px solid #253d53;
        }
        [data-testid="stSidebar"] > div:first-child {
            background: var(--navy);
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"],
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #e8f0f7;
        }
        [data-testid="stSidebar"] h1 {
            font-size: 1.25rem;
            letter-spacing: -0.02em;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] > label {
            color: #9fb3c6;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            padding: 0.55rem 0.65rem;
            border-radius: 0.6rem;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: var(--navy-soft);
        }
        [data-testid="stSidebar"] [role="radiogroup"] label p {
            font-weight: 600;
        }
        [data-testid="stMain"] .block-container {
            max-width: 1440px;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3 {
            color: var(--navy);
            letter-spacing: -0.025em;
        }
        [data-testid="stMetric"] {
            min-width: 0;
            min-height: 112px;
            padding: 1rem;
            border: 1px solid var(--line);
            border-radius: 0.9rem;
            background: var(--surface);
            box-shadow: 0 5px 18px rgba(16, 36, 58, 0.045);
        }
        [data-testid="stMetricLabel"] {
            min-width: 0;
        }
        [data-testid="stMetricLabel"] p {
            overflow-wrap: anywhere;
            white-space: normal;
            color: var(--muted);
            font-weight: 600;
        }
        [data-testid="stMetricValue"] {
            min-width: 0;
            color: var(--navy);
            font-size: clamp(1.45rem, 2vw, 2.1rem);
            font-weight: 750;
        }
        [data-testid="stMetricValue"] > div {
            overflow-wrap: anywhere;
            font-size: clamp(1.45rem, 2vw, 2.1rem);
            line-height: 1.15;
            white-space: normal;
        }
        [data-testid="stMetricDelta"] {
            overflow-wrap: anywhere;
            white-space: normal;
            color: var(--turquoise-dark);
        }
        [data-testid="stForm"] {
            padding: 1.25rem;
            border: 1px solid var(--line);
            border-radius: 1rem;
            background: var(--surface);
            box-shadow: 0 8px 26px rgba(16, 36, 58, 0.045);
        }
        [data-testid="stTabs"] button[role="tab"] {
            min-height: 3rem;
            color: #526579;
            font-weight: 650;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: var(--turquoise-dark);
            border-bottom-color: var(--turquoise);
        }
        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background-color: var(--turquoise);
        }
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            min-height: 2.8rem;
            border-radius: 0.55rem;
        }
        [data-testid="stWidgetLabel"] p {
            color: #334155;
            font-size: 0.9rem;
            font-weight: 600;
            line-height: 1.4;
        }
        [data-testid="stSlider"] [role="slider"] {
            background: var(--turquoise);
            border-color: var(--turquoise);
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] {
            gap: 0.75rem;
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label {
            min-height: 3.1rem;
            align-items: flex-start;
            padding: 0.8rem 1rem;
            border: 1px solid var(--line);
            border-radius: 0.75rem;
            background: var(--surface);
            line-height: 1.45;
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) {
            border-color: var(--turquoise);
            background: #effaf9;
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radio"][aria-checked="true"] {
            color: var(--turquoise-dark);
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--line);
            border-radius: 0.8rem;
            overflow: hidden;
            background: var(--surface);
        }
        div.stButton > button[kind="primary"],
        div[data-testid="stFormSubmitButton"] > button {
            min-height: 3.1rem;
            border: 0;
            border-radius: 0.65rem;
            background: var(--turquoise);
            font-weight: 700;
        }
        div.stButton > button[kind="primary"]:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: var(--turquoise-dark);
        }
        .form-column-title {
            margin: 0.35rem 0 0.8rem;
            padding-bottom: 0.55rem;
            border-bottom: 1px solid var(--line);
            color: var(--navy);
            font-size: 0.9rem;
            font-weight: 750;
        }
        .page-heading {
            margin: 0 0 1.6rem;
            padding: 0 0 1.15rem;
            border-bottom: 1px solid var(--line);
        }
        .page-eyebrow {
            margin: 0 0 0.35rem;
            color: var(--turquoise-dark);
            font-size: 0.75rem;
            font-weight: 750;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }
        .page-heading h1 {
            margin: 0;
            font-size: clamp(1.7rem, 3vw, 2.35rem);
            line-height: 1.2;
        }
        .page-heading p:last-child {
            margin: 0.55rem 0 0;
            color: var(--muted);
            font-size: 1rem;
        }
        .home-hero {
            margin-bottom: 1.5rem;
            padding: clamp(1.5rem, 4vw, 2.8rem);
            border: 1px solid #d5e7e9;
            border-radius: 1.2rem;
            background: linear-gradient(120deg, #ffffff 0%, #e8f7f6 100%);
            box-shadow: 0 12px 32px rgba(16, 36, 58, 0.06);
        }
        .home-hero .page-eyebrow {
            margin-bottom: 0.7rem;
        }
        .home-hero h1 {
            max-width: 900px;
            margin: 0;
            font-size: clamp(1.9rem, 4vw, 3rem);
            line-height: 1.12;
        }
        .home-hero .hero-description {
            max-width: 780px;
            margin: 1rem 0 1.15rem;
            color: #475569;
            font-size: 1.08rem;
            line-height: 1.65;
        }
        .hero-meta {
            color: #526579;
            font-size: 0.88rem;
            line-height: 1.8;
        }
        .feature-card, .grade-card {
            height: 100%;
            padding: 1.25rem;
            border: 1px solid var(--line);
            border-radius: 0.9rem;
            background: var(--surface);
            box-shadow: 0 6px 20px rgba(16, 36, 58, 0.045);
        }
        .feature-icon {
            display: inline-flex;
            width: 2.5rem;
            height: 2.5rem;
            align-items: center;
            justify-content: center;
            margin-bottom: 0.8rem;
            border-radius: 0.7rem;
            background: #e6f6f5;
            font-size: 1.25rem;
        }
        .feature-card h3, .grade-card h3 {
            margin: 0 0 0.55rem;
            font-size: 1.08rem;
        }
        .feature-card p, .grade-card p {
            margin: 0;
            color: var(--muted);
            line-height: 1.6;
        }
        .grade-card {
            border-top: 3px solid var(--turquoise);
        }
        .grade-card.grade-low { border-top-color: #dc5a5a; }
        .grade-card.grade-mid { border-top-color: #e5a331; }
        @media (max-width: 768px) {
            [data-testid="stMain"] .block-container {
                padding: 1.2rem 1rem 2rem;
            }
            [data-testid="stMetric"] {
                min-height: 0;
                padding: 0.85rem;
            }
            [data-testid="stMetricValue"],
            [data-testid="stMetricValue"] > div {
                font-size: 1.5rem;
            }
            [data-testid="stForm"] {
                padding: 0.8rem;
            }
            .feature-card, .grade-card {
                margin-bottom: 0.75rem;
            }
            [data-testid="stSidebar"] {
                border-right: 0;
            }
            [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] {
                flex-direction: column;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <header class="page-heading">
            <p class="page-eyebrow">{eyebrow}</p>
            <h1>{title}</h1>
            <p>{description}</p>
        </header>
        """,
        unsafe_allow_html=True,
    )


def page_home() -> None:
    st.markdown(
        """
        <section class="home-hero">
            <p class="page-eyebrow">PFA EMSI · DSIC 5 · 2025–2026</p>
            <h1>🎓 Comprendre et anticiper les performances académiques</h1>
            <p class="hero-description">
                Un espace d'exploration des données et des modèles de Machine Learning,
                conçu pour étudier le repérage précoce et l'accompagnement pédagogique.
            </p>
            <div class="hero-meta">
                École Marocaine des Sciences de l'Ingénieur (EMSI) ·
                Étudiant : Amchich El mehdi · Encadrante : Mme FARIS SOPHIA
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    render_ethical_notice()

    st.subheader("🎯 Objectif du projet")
    st.markdown(
        "L'application estime un niveau de performance selon trois classes alignées sur le système de notation sur 20."
    )

    grade1, grade2, grade3 = st.columns(3)
    with grade1:
        st.markdown(
            '<div class="grade-card grade-low"><h3>🔴 Faible · G₃ &lt; 10/20</h3>'
            '<p>Risque d’échec ou de rattrapage.</p></div>',
            unsafe_allow_html=True,
        )
    with grade2:
        st.markdown(
            '<div class="grade-card grade-mid"><h3>🟠 Moyen · 10 ≤ G₃ ≤ 13/20</h3>'
            '<p>Validation standard : Passable ou Assez bien.</p></div>',
            unsafe_allow_html=True,
        )
    with grade3:
        st.markdown(
            '<div class="grade-card"><h3>🟢 Élevé · G₃ ≥ 14/20</h3>'
            '<p>Excellence académique : Bien ou Très bien.</p></div>',
            unsafe_allow_html=True,
        )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Cohorte Principale (Maths)", "395 élèves", "33 attributs")
    col2.metric("Cohorte Secondaire (Portugais)", "649 élèves", "33 attributs")
    col3.metric("Modèles Comparés", "3 familles", "LogReg, RF, GB")
    col4.metric("Temps d'Inférence Cible", "< 3 secondes", "Temps réel")

    st.subheader("🧭 Explorer l'application")
    feature1, feature2, feature3 = st.columns(3)
    with feature1:
        st.markdown(
            '<div class="feature-card"><span class="feature-icon">🔮</span>'
            '<h3>Prédiction individuelle</h3><p>Simulez un profil étudiant et consultez la classe estimée, '
            'les probabilités et les facteurs explicatifs.</p></div>',
            unsafe_allow_html=True,
        )
    with feature2:
        st.markdown(
            '<div class="feature-card"><span class="feature-icon">📊</span>'
            '<h3>Exploration des données</h3><p>Analysez les statistiques descriptives, les distributions '
            'et les corrélations des deux cohortes.</p></div>',
            unsafe_allow_html=True,
        )
    with feature3:
        st.markdown(
            '<div class="feature-card"><span class="feature-icon">📈</span>'
            '<h3>Comparatif des modèles</h3><p>Comparez les métriques, matrices de confusion, '
            'variables importantes et limites des modèles.</p></div>',
            unsafe_allow_html=True,
        )


def page_prediction() -> None:
    render_page_header(
        "Prédiction",
        "🔮 Simulateur de prédiction individuelle",
        "Renseignez les indicateurs d'un étudiant pour estimer son niveau de performance académique.",
    )

    scenario_choice = st.radio(
        "Scénario de modélisation :",
        options=["early", "full"],
        format_func=lambda x: (
            "Scénario A — Détection Précoce (SANS G1/G2, sans fuite de données — Recommandé)"
            if x == "early"
            else "Scénario B — Suivi Semestriel (AVEC notes intermédiaires G1 et G2)"
        ),
        horizontal=True,
    )
    include_grades = scenario_choice == "full"

    with st.form("student_prediction_form"):
        tab1, tab2, tab3 = st.tabs(["📚 Parcours Académique", "🏠 Contexte Socio-Familial", "🌱 Habitudes & Vie"])

        with tab1:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Parcours scolaire</p>', unsafe_allow_html=True)
                school = st.selectbox("Établissement", ["GP", "MS"], format_func=lambda x: "Gabriel Pereira (GP)" if x == "GP" else "Mousinho da Silveira (MS)")
                studytime = st.selectbox("Temps d'étude hebdomadaire", [1, 2, 3, 4], index=1, format_func=lambda x: {1: "1 (< 2h)", 2: "2 (2 à 5h)", 3: "3 (5 à 10h)", 4: "4 (> 10h)"}[x])
                failures = st.number_input("Échecs scolaires antérieurs (0 à 4)", min_value=-1, max_value=10, value=0, step=1, help="Plage valide : 0 à 4")
            with c2:
                st.markdown('<p class="form-column-title">Assiduité et soutien</p>', unsafe_allow_html=True)
                absences = st.number_input("Nombre d'absences (0 à 93)", min_value=-5, max_value=150, value=4, step=1, help="Plage valide : 0 à 93")
                schoolsup = st.selectbox("Soutien scolaire de l'école", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                paid = st.selectbox("Cours particuliers payants", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
            with c3:
                st.markdown('<p class="form-column-title">Projet et mobilité</p>', unsafe_allow_html=True)
                higher = st.selectbox("Souhaite faire des études supérieures", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                activities = st.selectbox("Activités extra-scolaires", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                traveltime = st.selectbox("Temps de trajet domicile-école", [1, 2, 3, 4], index=0, format_func=lambda x: {1: "1 (< 15 min)", 2: "2 (15-30 min)", 3: "3 (30-60 min)", 4: "4 (> 1h)"}[x])

            if include_grades:
                st.markdown("---")
                gc1, gc2 = st.columns(2)
                g1 = gc1.number_input("Note Période 1 — G1 (0 à 20)", min_value=-1.0, max_value=25.0, value=11.0, step=0.5)
                g2 = gc2.number_input("Note Période 2 — G2 (0 à 20)", min_value=-1.0, max_value=25.0, value=11.0, step=0.5)

        with tab2:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Profil étudiant</p>', unsafe_allow_html=True)
                sex = st.selectbox("Sexe", ["F", "M"], format_func=lambda x: "Féminin (F)" if x == "F" else "Masculin (M)")
                age = st.number_input("Âge (15 à 22 ans)", min_value=10, max_value=35, value=17, step=1, help="Plage valide : 15 à 22")
                address = st.selectbox("Milieu d'habitation", ["U", "R"], format_func=lambda x: "Urbain (U)" if x == "U" else "Rural (R)")
                famsize = st.selectbox("Taille de la famille", ["GT3", "LE3"], format_func=lambda x: "> 3 personnes (GT3)" if x == "GT3" else "≤ 3 personnes (LE3)")
            with c2:
                st.markdown('<p class="form-column-title">Parents et éducation</p>', unsafe_allow_html=True)
                Pstatus = st.selectbox("Statut des parents", ["T", "A"], format_func=lambda x: "Vivent ensemble (T)" if x == "T" else "Séparés (A)")
                Medu = st.selectbox("Niveau d'études de la mère", [0, 1, 2, 3, 4], index=3, format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                Fedu = st.selectbox("Niveau d'études du père", [0, 1, 2, 3, 4], index=2, format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                guardian = st.selectbox("Tuteur légal", ["mother", "father", "other"], format_func=lambda x: {"mother": "Mère", "father": "Père", "other": "Autre"}[x])
            with c3:
                st.markdown('<p class="form-column-title">Environnement familial</p>', unsafe_allow_html=True)
                Mjob = st.selectbox("Profession de la mère", ["services", "teacher", "health", "at_home", "other"])
                Fjob = st.selectbox("Profession du père", ["other", "services", "teacher", "health", "at_home"])
                reason = st.selectbox("Raison du choix de l'école", ["course", "home", "reputation", "other"])
                famsup = st.selectbox("Soutien éducatif familial", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")

        with tab3:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Accès et relations</p>', unsafe_allow_html=True)
                nursery = st.selectbox("A fréquenté la maternelle", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                internet = st.selectbox("Accès Internet à domicile", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                romantic = st.selectbox("En couple (relation amoureuse)", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
            with c2:
                st.markdown('<p class="form-column-title">Vie quotidienne</p>', unsafe_allow_html=True)
                famrel = st.slider("Qualité des relations familiales (1 à 5)", 1, 5, 4)
                freetime = st.slider("Temps libre après l'école (1 à 5)", 1, 5, 3)
                goout = st.slider("Sorties avec des amis (1 à 5)", 1, 5, 3)
            with c3:
                st.markdown('<p class="form-column-title">Santé et habitudes</p>', unsafe_allow_html=True)
                Dalc = st.slider("Consommation alcool semaine (1 à 5)", 1, 5, 1)
                Walc = st.slider("Consommation alcool week-end (1 à 5)", 1, 5, 2)
                health = st.slider("État de santé général (1 à 5)", 1, 5, 4)

        submitted = st.form_submit_button("⚡ Calculer la Prédiction", type="primary", use_container_width=True)

    if submitted:
        raw_input = {
            "school": school, "sex": sex, "age": int(age), "address": address,
            "famsize": famsize, "Pstatus": Pstatus, "Medu": int(Medu), "Fedu": int(Fedu),
            "Mjob": Mjob, "Fjob": Fjob, "reason": reason, "guardian": guardian,
            "traveltime": int(traveltime), "studytime": int(studytime), "failures": int(failures),
            "schoolsup": schoolsup, "famsup": famsup, "paid": paid, "activities": activities,
            "nursery": nursery, "higher": higher, "internet": internet, "romantic": romantic,
            "famrel": int(famrel), "freetime": int(freetime), "goout": int(goout),
            "Dalc": int(Dalc), "Walc": int(Walc), "health": int(health), "absences": int(absences),
        }
        if include_grades:
            raw_input["G1"] = float(g1)
            raw_input["G2"] = float(g2)

        try:
            result = predict_student_performance(raw_input, scenario=scenario_choice, models_dir=MODELS_DIR)
        except ValueError as err:
            st.error(f"❌ **Entrée invalide détectée :** {err}")
            return

        cls_info = result["class_info"]
        st.divider()
        st.subheader("🎯 Résultat de la Prédiction")

        res_c1, res_c2 = st.columns([1.2, 1.8])
        with res_c1:
            st.markdown(
                f"""
                <div style="padding:18px; border-radius:10px; border-left: 6px solid {cls_info['color']}; background-color:#f8fafc;">
                    <h3 style="margin:0; color:{cls_info['color']};">Niveau estimé : {cls_info['label']}</h3>
                    <p style="margin:8px 0 4px 0;"><strong>Modèle utilisé :</strong> {result['model_name']} ({'Scénario A' if scenario_choice=='early' else 'Scénario B'})</p>
                    <p style="margin:0 0 8px 0;"><strong>Temps de réponse :</strong> {result['inference_time_ms']} ms (&lt; 3000 ms requis)</p>
                    <p style="margin:0; color:#334155;">{cls_info['advice']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with res_c2:
            st.markdown("**Probabilités estimées par classe :**")
            probs = result["probabilities"]
            for label, p in probs.items():
                st.progress(p, text=f"{label} : {p * 100:.1f}%")

        st.subheader("🔍 Facteurs clés de ce profil")
        for driver in result["profile_drivers"]:
            st.markdown(f"- {driver}")

        render_ethical_notice()


def page_eda() -> None:
    render_page_header(
        "Exploration des données",
        "📊 Analyse exploratoire des données",
        "Consultez les statistiques descriptives, les distributions et les relations entre variables.",
    )
    subject = st.selectbox("Cohorte à inspecter :", ["mat", "por"], format_func=lambda x: "Mathématiques (N=395)" if x == "mat" else "Portugais (N=649)")
    df = load_cleaned_data(subject)

    c1, c2, c3 = st.columns(3)
    c1.metric("Nombre d'étudiants", len(df))
    c2.metric("Moyenne G3 (/20)", f"{df['G3'].mean():.2f}")
    c3.metric("Valeurs manquantes", int(df.isnull().sum().sum()))

    st.subheader("1. Statistiques Descriptives")
    st.dataframe(df.describe().T[["count", "mean", "std", "min", "50%", "max"]].round(2), use_container_width=True)

    st.subheader("2. Planches Graphiques d'Analyse Exploratoire")
    fig_files = [
        ("01_distribution_g3_et_classes.png", "Distribution de la note finale G3 et répartition des 3 classes"),
        ("02_matrice_correlation.png", "Matrice de corrélation de Pearson et impact du Data Leakage (G1/G2)"),
        ("03_impact_variables_cles.png", "Impact des échecs passés, du temps d'étude, de Medu et des absences"),
        ("04_facteurs_sociaux_comportementaux.png", "Facteurs socio-éducatifs et habitudes de vie"),
        ("05_comparaison_desequilibre_mat_por.png", "Diagnostic du déséquilibre des classes (Maths vs Portugais)"),
    ]
    for fname, caption in fig_files:
        fpath = os.path.join(FIGURES_DIR, fname)
        if os.path.exists(fpath):
            st.image(fpath, caption=caption, use_container_width=True)


def page_benchmark() -> None:
    render_page_header(
        "Évaluation",
        "📈 Synthèse et comparatif des modèles",
        "Comparez les performances des modèles et consultez leurs limites et précautions d'usage.",
    )
    df_comp = load_comparison_table()
    meta = get_cached_metadata()

    if not df_comp.empty:
        st.subheader("1. Tableau Comparatif Multi-Métriques (Jeu de Test — 20%)")
        st.dataframe(df_comp.drop(columns=["scenario_key"]), use_container_width=True, hide_index=True)

    st.subheader("2. Visualisations d'Évaluation & Explicabilité")
    for fname, caption in [
        ("06_comparatif_modeles.png", "Comparaison des 5 métriques (Accuracy, Précision, Rappel, F1-Macro)"),
        ("07_matrices_confusion.png", "Matrices de confusion sur le jeu de test (Scénarios A et B)"),
        ("08_importance_variables.png", "Importance des variables explicatives pour les modèles retenus"),
    ]:
        fpath = os.path.join(FIGURES_DIR, fname)
        if os.path.exists(fpath):
            st.image(fpath, caption=caption, use_container_width=True)

    sel_early = meta["best_selection"]["early"]
    sel_full = meta["best_selection"]["full"]

    st.subheader("3. Justification des Modèles Retenus")
    st.success(
        f"**Scénario A (Détection Précoce — Sans G1/G2) :** Modèle retenu = **{sel_early['selected_model']}** "
        f"(Accuracy = `{sel_early['metrics']['accuracy']:.4f}`, F1-Macro = `{sel_early['metrics']['f1_macro']:.4f}`)."
    )
    st.info(
        f"**Scénario B (Suivi Semestriel — Avec G1/G2) :** Modèle retenu = **{sel_full['selected_model']}** "
        f"(Accuracy = `{sel_full['metrics']['accuracy']:.4f}`, F1-Macro = `{sel_full['metrics']['f1_macro']:.4f}`). "
        "L'écart important entre A et B illustre quantitativement l'impact de la fuite de données liée aux notes intermédiaires."
    )

    st.subheader("4. Limites du Modèle et Précautions Éthiques (Objectif O8)")
    st.markdown(
        """
        - **Taille et contexte des données :** L'échantillon principal compte **395 étudiants** issus de deux lycées portugais (2008). Les résultats ne sont pas directement généralisables à d'autres pays ou filières sans ré-entraînement local.
        - **Plafond prédictif sans notes intermédiaires :** Sans $G_1$ et $G_2$, la réussite académique dépend aussi de facteurs non mesurés (motivation, santé mentale, qualité pédagogique, événements personnels).
        - **Biais potentiel de causalité inverse :** Des variables comme `schoolsup` reflètent une aide attribuée *après* des difficultés constatées.
        - **Usage éthique :** L'outil reste un **indicateur exploratoire d'aide à l'accompagnement** et ne doit jamais remplacer l'évaluation humaine.
        """
    )


def main() -> None:
    apply_app_styles()
    st.sidebar.title("PFA — EMSI DSIC 5")
    st.sidebar.caption("Amchich El mehdi | Encadrante : Mme FARIS SOPHIA")

    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Accueil & Contexte",
            "🔮 Prédiction Individuelle",
            "📊 Exploration des Données (EDA)",
            "📈 Synthèse & Comparatif Modèles",
        ],
    )

    if page == "🏠 Accueil & Contexte":
        page_home()
    elif page == "🔮 Prédiction Individuelle":
        page_prediction()
    elif page == "📊 Exploration des Données (EDA)":
        page_eda()
    elif page == "📈 Synthèse & Comparatif Modèles":
        page_benchmark()


if __name__ == "__main__":
    main()
