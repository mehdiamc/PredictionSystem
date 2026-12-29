"""
Application Web Streamlit — Prédiction des Performances Académiques (PFA EMSI 2025/2026)
Interface 2027 Glassmorphique & Télémétrie Interactive
Auteur : Amchich El mehdi (DSIC 5) | Encadrante : Mme FARIS SOPHIA
"""

import html
import os
import re
import pandas as pd
import streamlit as st

from src.history_store import (
    get_recent_predictions,
    get_visit_counter,
    increment_visit_counter,
    is_db_configured,
    is_redis_configured,
    record_prediction,
)
from src.inference import (
    predict_student_performance,
    load_model_and_metadata,
)
from src.styles import apply_2027_styles
from src.ui_components import (
    ICONS,
    render_section_title,
    render_page_header,
    render_ethical_notice,
    render_autonomous_pipeline_showcase,
    render_prediction_telemetry,
    plot_g3_distribution,
    plot_class_balance,
    plot_correlation_heatmap,
    plot_key_driver_box,
    plot_model_comparison,
    plot_confusion_matrix_plotly,
    plot_feature_importance,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
FIGURES_DIR = os.path.join(REPORTS_DIR, "figures")

st.set_page_config(
    page_title="EduPredict AI 2027 — PFA EMSI",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="auto",
)

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}

STUDENT_PRESETS = {
    "risk": {
        "school": "MS", "studytime": 1, "failures": 2, "absences": 18,
        "schoolsup": "yes", "paid": "no", "higher": "no", "activities": "no",
        "traveltime": 3, "sex": "M", "age": 19, "address": "R", "famsize": "GT3",
        "Pstatus": "A", "Medu": 1, "Fedu": 1, "guardian": "other",
        "Mjob": "at_home", "Fjob": "other", "reason": "other", "famsup": "no",
        "nursery": "no", "internet": "no", "romantic": "yes",
        "famrel": 2, "freetime": 4, "goout": 5, "Dalc": 3, "Walc": 4, "health": 2,
        "G1": 7.5, "G2": 7.0,
    },
    "mid": {
        "school": "GP", "studytime": 2, "failures": 0, "absences": 4,
        "schoolsup": "no", "paid": "no", "higher": "yes", "activities": "yes",
        "traveltime": 1, "sex": "F", "age": 17, "address": "U", "famsize": "GT3",
        "Pstatus": "T", "Medu": 3, "Fedu": 2, "guardian": "mother",
        "Mjob": "services", "Fjob": "other", "reason": "course", "famsup": "yes",
        "nursery": "yes", "internet": "yes", "romantic": "no",
        "famrel": 4, "freetime": 3, "goout": 3, "Dalc": 1, "Walc": 2, "health": 4,
        "G1": 11.5, "G2": 12.0,
    },
    "top": {
        "school": "GP", "studytime": 4, "failures": 0, "absences": 0,
        "schoolsup": "no", "paid": "yes", "higher": "yes", "activities": "yes",
        "traveltime": 1, "sex": "F", "age": 16, "address": "U", "famsize": "LE3",
        "Pstatus": "T", "Medu": 4, "Fedu": 4, "guardian": "mother",
        "Mjob": "teacher", "Fjob": "health", "reason": "reputation", "famsup": "yes",
        "nursery": "yes", "internet": "yes", "romantic": "no",
        "famrel": 5, "freetime": 2, "goout": 2, "Dalc": 1, "Walc": 1, "health": 5,
        "G1": 16.5, "G2": 17.0,
    },
}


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


def _apply_preset(preset_key: str) -> None:
    for k, v in STUDENT_PRESETS[preset_key].items():
        st.session_state[f"pred_{k}"] = v


def _init_prediction_defaults() -> None:
    if "pred_initialized" not in st.session_state:
        _apply_preset("mid")
        st.session_state["pred_initialized"] = True


def page_home() -> None:
    st.markdown(
        """
        <section class="hero-2027 anim-enter">
            <div class="eyebrow-pill">
                <span class="live-dot"></span>
                PFA EMSI · DSIC 5 · Édition 2025–2026
            </div>
            <h1 class="hero-title">Anticiper la réussite académique par Machine Learning</h1>
            <p class="hero-subtitle">
                Une plateforme d'intelligence pédagogique nouvelle génération : analyse exploratoire interactive,
                modèles entraînés sans fuite de données et simulateur individuel explicable en temps réel.
            </p>
            <div class="hero-meta-row">
                <span class="hero-meta-item">Établissement : <strong>EMSI</strong></span>
                <span class="hero-meta-item">Auteur : <strong>Amchich El mehdi</strong></span>
                <span class="hero-meta-item">Encadrante : <strong>Mme FARIS SOPHIA</strong></span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    render_section_title("cpu", "Architecture du Pipeline IA en Direct")
    render_autonomous_pipeline_showcase()

    render_ethical_notice()

    render_section_title("target", "Taxonomie des Performances (Barème /20)")
    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown(
            """
            <div class="glass-card grade-tier low anim-enter anim-delay-1">
                <span class="tier-badge low">G3 &lt; 10 / 20</span>
                <h3>Niveau Faible</h3>
                <p>Risque élevé d'échec ou de rattrapage. Déclenche une recommandation de tutorat ciblé.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g2:
        st.markdown(
            """
            <div class="glass-card grade-tier mid anim-enter anim-delay-2">
                <span class="tier-badge mid">10 ≤ G3 ≤ 13 / 20</span>
                <h3>Niveau Moyen</h3>
                <p>Validation standard (Passable à Assez Bien) avec marge de progression identifiable.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g3:
        st.markdown(
            """
            <div class="glass-card grade-tier high anim-enter anim-delay-3">
                <span class="tier-badge high">G3 ≥ 14 / 20</span>
                <h3>Niveau Élevé</h3>
                <p>Excellence académique (Bien à Très Bien) portée par la régularité et l'assiduité.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:1.1rem'></div>", unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Cohorte Maths", "395 élèves", "33 attributs UCI")
    k2.metric("Cohorte Portugais", "649 élèves", "33 attributs UCI")
    k3.metric("Familles ML", "3 modèles", "LogReg · RF · GB")
    k4.metric("Latence Cible", "< 3 000 ms", "Inférence temps réel")

    render_section_title("compass", "Modules de la Plateforme")
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown(
            f"""
            <div class="glass-card anim-enter anim-delay-1">
                <div class="card-icon-box">{ICONS["sparkles"]}</div>
                <h3>Simulateur Individuel</h3>
                <p>Testez des profils types ou personnalisés, basculez entre Scénario A et B, et inspectez la jauge de confiance.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f2:
        st.markdown(
            f"""
            <div class="glass-card anim-enter anim-delay-2">
                <div class="card-icon-box cyan">{ICONS["chart"]}</div>
                <h3>Exploration Interactive (EDA)</h3>
                <p>Explorez les distributions G3, matrices de corrélation et variables clés sur des graphiques dynamiques.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with f3:
        st.markdown(
            f"""
            <div class="glass-card anim-enter anim-delay-3">
                <div class="card-icon-box indigo">{ICONS["layers"]}</div>
                <h3>Benchmark & Explicabilité</h3>
                <p>Comparez les 5 métriques d'évaluation, matrices de confusion et importances des variables.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def page_prediction() -> None:
    _init_prediction_defaults()
    render_page_header(
        "Inférence Temps Réel",
        "Simulateur de Prédiction Individuelle",
        "Configurez un profil étudiant ou chargez un profil type en un clic pour estimer son niveau de performance.",
    )

    p_col1, p_col2, p_col3, p_col4 = st.columns([1.1, 1, 1, 1])
    with p_col1:
        st.markdown(
            "<p style='margin-top:0.55rem;color:#94A3B8;font-size:0.88rem;font-weight:600;'>Profils rapides :</p>",
            unsafe_allow_html=True,
        )
    if p_col2.button("Profil à Risque", use_container_width=True):
        _apply_preset("risk")
        st.rerun()
    if p_col3.button("Profil Standard", use_container_width=True):
        _apply_preset("mid")
        st.rerun()
    if p_col4.button("Profil Excellence", use_container_width=True):
        _apply_preset("top")
        st.rerun()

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
        tab1, tab2, tab3 = st.tabs(["Parcours Académique", "Contexte Socio-Familial", "Habitudes & Vie"])

        with tab1:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Parcours scolaire</p>', unsafe_allow_html=True)
                school = st.selectbox(
                    "Établissement", ["GP", "MS"], key="pred_school",
                    format_func=lambda x: "Gabriel Pereira (GP)" if x == "GP" else "Mousinho da Silveira (MS)",
                )
                studytime = st.selectbox(
                    "Temps d'étude hebdomadaire", [1, 2, 3, 4], key="pred_studytime",
                    format_func=lambda x: {1: "1 (< 2h)", 2: "2 (2 à 5h)", 3: "3 (5 à 10h)", 4: "4 (> 10h)"}[x],
                )
                failures = st.number_input(
                    "Échecs scolaires antérieurs (0 à 4)", min_value=-1, max_value=10, step=1, key="pred_failures",
                    help="Plage valide : 0 à 4",
                )
            with c2:
                st.markdown('<p class="form-column-title">Assiduité & soutien</p>', unsafe_allow_html=True)
                absences = st.number_input(
                    "Nombre d'absences (0 à 93)", min_value=-5, max_value=150, step=1, key="pred_absences",
                    help="Plage valide : 0 à 93",
                )
                schoolsup = st.selectbox(
                    "Soutien scolaire de l'école", ["no", "yes"], key="pred_schoolsup",
                    format_func=lambda x: "Oui" if x == "yes" else "Non",
                )
                paid = st.selectbox(
                    "Cours particuliers payants", ["no", "yes"], key="pred_paid",
                    format_func=lambda x: "Oui" if x == "yes" else "Non",
                )
            with c3:
                st.markdown('<p class="form-column-title">Projet & mobilité</p>', unsafe_allow_html=True)
                higher = st.selectbox(
                    "Souhaite faire des études supérieures", ["yes", "no"], key="pred_higher",
                    format_func=lambda x: "Oui" if x == "yes" else "Non",
                )
                activities = st.selectbox(
                    "Activités extra-scolaires", ["yes", "no"], key="pred_activities",
                    format_func=lambda x: "Oui" if x == "yes" else "Non",
                )
                traveltime = st.selectbox(
                    "Temps de trajet domicile-école", [1, 2, 3, 4], key="pred_traveltime",
                    format_func=lambda x: {1: "1 (< 15 min)", 2: "2 (15-30 min)", 3: "3 (30-60 min)", 4: "4 (> 1h)"}[x],
                )

            if include_grades:
                st.markdown("---")
                gc1, gc2 = st.columns(2)
                g1 = gc1.number_input("Note Période 1 — G1 (0 à 20)", min_value=-1.0, max_value=25.0, step=0.5, key="pred_G1")
                g2 = gc2.number_input("Note Période 2 — G2 (0 à 20)", min_value=-1.0, max_value=25.0, step=0.5, key="pred_G2")

        with tab2:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Profil étudiant</p>', unsafe_allow_html=True)
                sex = st.selectbox("Sexe", ["F", "M"], key="pred_sex", format_func=lambda x: "Féminin (F)" if x == "F" else "Masculin (M)")
                age = st.number_input("Âge (15 à 22 ans)", min_value=10, max_value=35, step=1, key="pred_age", help="Plage valide : 15 à 22")
                address = st.selectbox("Milieu d'habitation", ["U", "R"], key="pred_address", format_func=lambda x: "Urbain (U)" if x == "U" else "Rural (R)")
                famsize = st.selectbox("Taille de la famille", ["GT3", "LE3"], key="pred_famsize", format_func=lambda x: "> 3 personnes (GT3)" if x == "GT3" else "≤ 3 personnes (LE3)")
            with c2:
                st.markdown('<p class="form-column-title">Parents & éducation</p>', unsafe_allow_html=True)
                Pstatus = st.selectbox("Statut des parents", ["T", "A"], key="pred_Pstatus", format_func=lambda x: "Vivent ensemble (T)" if x == "T" else "Séparés (A)")
                Medu = st.selectbox("Niveau d'études de la mère", [0, 1, 2, 3, 4], key="pred_Medu", format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                Fedu = st.selectbox("Niveau d'études du père", [0, 1, 2, 3, 4], key="pred_Fedu", format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                guardian = st.selectbox("Tuteur légal", ["mother", "father", "other"], key="pred_guardian", format_func=lambda x: {"mother": "Mère", "father": "Père", "other": "Autre"}[x])
            with c3:
                st.markdown('<p class="form-column-title">Environnement familial</p>', unsafe_allow_html=True)
                Mjob = st.selectbox("Profession de la mère", ["services", "teacher", "health", "at_home", "other"], key="pred_Mjob")
                Fjob = st.selectbox("Profession du père", ["other", "services", "teacher", "health", "at_home"], key="pred_Fjob")
                reason = st.selectbox("Raison du choix de l'école", ["course", "home", "reputation", "other"], key="pred_reason")
                famsup = st.selectbox("Soutien éducatif familial", ["yes", "no"], key="pred_famsup", format_func=lambda x: "Oui" if x == "yes" else "Non")

        with tab3:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<p class="form-column-title">Accès & relations</p>', unsafe_allow_html=True)
                nursery = st.selectbox("A fréquenté la maternelle", ["yes", "no"], key="pred_nursery", format_func=lambda x: "Oui" if x == "yes" else "Non")
                internet = st.selectbox("Accès Internet à domicile", ["yes", "no"], key="pred_internet", format_func=lambda x: "Oui" if x == "yes" else "Non")
                romantic = st.selectbox("En couple (relation amoureuse)", ["no", "yes"], key="pred_romantic", format_func=lambda x: "Oui" if x == "yes" else "Non")
            with c2:
                st.markdown('<p class="form-column-title">Vie quotidienne</p>', unsafe_allow_html=True)
                famrel = st.slider("Qualité des relations familiales (1 à 5)", 1, 5, key="pred_famrel")
                freetime = st.slider("Temps libre après l'école (1 à 5)", 1, 5, key="pred_freetime")
                goout = st.slider("Sorties avec des amis (1 à 5)", 1, 5, key="pred_goout")
            with c3:
                st.markdown('<p class="form-column-title">Santé & habitudes</p>', unsafe_allow_html=True)
                Dalc = st.slider("Consommation alcool semaine (1 à 5)", 1, 5, key="pred_Dalc")
                Walc = st.slider("Consommation alcool week-end (1 à 5)", 1, 5, key="pred_Walc")
                health = st.slider("État de santé général (1 à 5)", 1, 5, key="pred_health")

        submitted = st.form_submit_button("Lancer la Prédiction IA", type="primary", use_container_width=True)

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
            st.error(f"Entrée invalide détectée : {err}")
            return

        render_section_title("target", "Télémétrie du Diagnostic")
        render_prediction_telemetry(result, scenario_choice)

        # Sauvegarde optionnelle dans PostgreSQL (si lancé via Docker Compose / Terraform)
        if record_prediction(result):
            st.toast("Prédiction enregistrée dans l'historique PostgreSQL.", icon="💾")

        render_section_title("brain", "Facteurs Clés du Profil")
        d_cols = st.columns(min(3, max(1, len(result["profile_drivers"]))))
        for idx, driver in enumerate(result["profile_drivers"]):
            formatted_driver = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(driver))
            with d_cols[idx % len(d_cols)]:
                st.markdown(
                    f'<div class="glass-card" style="padding:1rem; margin-bottom:0.7rem;"><p style="color:#E2E8F0;margin:0;">{formatted_driver}</p></div>',
                    unsafe_allow_html=True,
                )

        render_ethical_notice()

    if is_db_configured():
        recent = get_recent_predictions(limit=5)
        if recent:
            render_section_title("layers", "Historique récent (PostgreSQL)")
            st.dataframe(pd.DataFrame(recent), use_container_width=True, hide_index=True)


def page_eda() -> None:
    render_page_header(
        "Exploration Interactive",
        "Analyse Exploratoire des Données (EDA)",
        "Visualisez les distributions, corrélations et facteurs d'influence des deux cohortes UCI.",
    )
    subject = st.selectbox(
        "Cohorte à inspecter :",
        ["mat", "por"],
        format_func=lambda x: "Mathématiques (N = 395)" if x == "mat" else "Portugais (N = 649)",
    )
    df = load_cleaned_data(subject)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Étudiants", len(df), "100% complets")
    c2.metric("Moyenne G3", f"{df['G3'].mean():.2f} / 20", f"Écart-type {df['G3'].std():.2f}")
    c3.metric("Taux de réussite (≥10)", f"{(df['G3'] >= 10).mean() * 100:.1f}%", "Seuil académique")
    c4.metric("Valeurs manquantes", int(df.isnull().sum().sum()), "Dataset audité")

    tab_viz, tab_corr, tab_stats, tab_plates = st.tabs([
        "Distributions & Classes",
        "Corrélations & Facteurs Clés",
        "Statistiques Descriptives",
        "Planches Recherche (PNG)",
    ])

    with tab_viz:
        v1, v2 = st.columns([1.3, 1])
        with v1:
            st.plotly_chart(plot_g3_distribution(df), use_container_width=True, config=PLOTLY_CONFIG)
        with v2:
            st.plotly_chart(plot_class_balance(df), use_container_width=True, config=PLOTLY_CONFIG)

    with tab_corr:
        st.plotly_chart(plot_correlation_heatmap(df), use_container_width=True, config=PLOTLY_CONFIG)
        d1, d2 = st.columns(2)
        with d1:
            st.plotly_chart(plot_key_driver_box(df, "failures", "Impact des échecs passés sur G3"), use_container_width=True, config=PLOTLY_CONFIG)
        with d2:
            st.plotly_chart(plot_key_driver_box(df, "studytime", "Impact du temps d'étude hebdomadaire sur G3"), use_container_width=True, config=PLOTLY_CONFIG)

    with tab_stats:
        st.dataframe(df.describe().T[["count", "mean", "std", "min", "50%", "max"]].round(2), use_container_width=True)

    with tab_plates:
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
        "Évaluation & Explicabilité",
        "Synthèse & Comparatif des Modèles",
        "Comparez les performances sur le jeu de test (20%), inspectez les matrices de confusion et l'importance des variables.",
    )
    df_comp = load_comparison_table()
    meta = get_cached_metadata()
    sel_early = meta["best_selection"]["early"]
    sel_full = meta["best_selection"]["full"]
    class_names = meta.get("class_names", ["Faible", "Moyen", "Élevé"])

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Meilleur Scénario A", sel_early["selected_model"], f"F1-Macro {sel_early['metrics']['f1_macro']:.4f}")
    m2.metric("Accuracy Scénario A", f"{sel_early['metrics']['accuracy'] * 100:.1f}%", "Sans G1/G2")
    m3.metric("Meilleur Scénario B", sel_full["selected_model"], f"F1-Macro {sel_full['metrics']['f1_macro']:.4f}")
    m4.metric("Accuracy Scénario B", f"{sel_full['metrics']['accuracy'] * 100:.1f}%", "Avec G1/G2")

    tab_bench, tab_cm, tab_imp, tab_limits = st.tabs([
        "Comparatif Multi-Métriques",
        "Matrices de Confusion",
        "Importance des Variables",
        "Limites & Éthique",
    ])

    with tab_bench:
        if not df_comp.empty:
            st.plotly_chart(plot_model_comparison(df_comp), use_container_width=True, config=PLOTLY_CONFIG)
            st.dataframe(df_comp.drop(columns=["scenario_key"]), use_container_width=True, hide_index=True)

    with tab_cm:
        c_a, c_b = st.columns(2)
        with c_a:
            st.plotly_chart(
                plot_confusion_matrix_plotly(
                    sel_early["metrics"]["confusion_matrix"],
                    class_names,
                    f"Scénario A — {sel_early['selected_model']}",
                ),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
        with c_b:
            st.plotly_chart(
                plot_confusion_matrix_plotly(
                    sel_full["metrics"]["confusion_matrix"],
                    class_names,
                    f"Scénario B — {sel_full['selected_model']}",
                ),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with tab_imp:
        i_a, i_b = st.columns(2)
        with i_a:
            st.plotly_chart(
                plot_feature_importance(sel_early["top_features"], f"Top Variables — Scénario A ({sel_early['selected_model']})"),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )
        with i_b:
            st.plotly_chart(
                plot_feature_importance(sel_full["top_features"], f"Top Variables — Scénario B ({sel_full['selected_model']})"),
                use_container_width=True,
                config=PLOTLY_CONFIG,
            )

    with tab_limits:
        l1, l2 = st.columns(2)
        with l1:
            st.markdown(
                """
                <div class="glass-card" style="margin-bottom:1rem;">
                    <h3>Taille et contexte des données</h3>
                    <p>L'échantillon principal compte 395 étudiants issus de deux lycées portugais (2008). Les résultats nécessitent un ré-entraînement local avant tout déploiement dans une autre filière.</p>
                </div>
                <div class="glass-card">
                    <h3>Biais de causalité inverse</h3>
                    <p>Des variables comme <code>schoolsup</code> reflètent une aide attribuée <em>après</em> des difficultés constatées, et non une cause d'échec.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with l2:
            st.markdown(
                """
                <div class="glass-card" style="margin-bottom:1rem;">
                    <h3>Plafond prédictif sans G1/G2</h3>
                    <p>Sans notes intermédiaires, la réussite dépend aussi de facteurs non mesurés (motivation, santé mentale, pédagogie, événements personnels).</p>
                </div>
                <div class="glass-card">
                    <h3>Usage éthique strict</h3>
                    <p>L'application reste un outil exploratoire d'aide au repérage précoce pour le tutorat et ne remplace jamais l'évaluation humaine.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def main() -> None:
    apply_2027_styles()

    st.sidebar.markdown(
        f"""
        <div style="padding:0.4rem 0.2rem 1rem; border-bottom:1px solid rgba(148,163,184,0.14); margin-bottom:1rem;">
            <div style="display:flex; align-items:center; gap:0.6rem; color:#00F5D4; margin-bottom:0.35rem;">
                {ICONS["brain"]}
                <span style="font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.1rem; color:#F8FAFC;">EduPredict AI</span>
            </div>
            <div style="font-family:'Fira Code',monospace; font-size:0.72rem; color:#94A3B8;">
                PFA EMSI · DSIC 5 · 2025/2026
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Accueil & Contexte",
            "Prédiction Individuelle",
            "Exploration des Données",
            "Comparatif Modèles",
        ],
    )

    if "visit_counted" not in st.session_state:
        st.session_state["visit_count"] = increment_visit_counter()
        st.session_state["visit_counted"] = True
    else:
        st.session_state["visit_count"] = get_visit_counter()

    infra_badges = []
    if is_db_configured():
        infra_badges.append("PostgreSQL connecté")
    if is_redis_configured() and st.session_state.get("visit_count") is not None:
        infra_badges.append(f"Redis : {st.session_state['visit_count']} visite(s)")
    infra_html = (
        f"<br/><strong>Services :</strong> {' · '.join(infra_badges)}"
        if infra_badges
        else ""
    )

    st.sidebar.markdown(
        f"""
        <div style="margin-top:1.5rem; padding:0.9rem; border-radius:0.75rem; background:rgba(15,23,42,0.7); border:1px solid rgba(148,163,184,0.14);">
            <div style="font-family:'Fira Code',monospace; font-size:0.7rem; color:#00F5D4; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:0.4rem;">
                Système Actif
            </div>
            <div style="font-size:0.8rem; color:#CBD5E1; line-height:1.5;">
                <strong>Étudiant :</strong> Amchich El mehdi<br/>
                <strong>Encadrante :</strong> Mme FARIS SOPHIA{infra_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if page == "Accueil & Contexte":
        page_home()
    elif page == "Prédiction Individuelle":
        page_prediction()
    elif page == "Exploration des Données":
        page_eda()
    elif page == "Comparatif Modèles":
        page_benchmark()


if __name__ == "__main__":
    main()
