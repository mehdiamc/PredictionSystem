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


def page_home() -> None:
    st.title("🎓 Système de Prédiction des Performances Académiques par Machine Learning")
    st.markdown(
        "**Projet de Fin d'Année (PFA) 2025–2026** | **Filière :** DSIC — 5ème Année | "
        "**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  \n"
        "**Étudiant :** Amchich El mehdi | **Encadrante académique :** Mme FARIS SOPHIA"
    )
    st.divider()

    render_ethical_notice()

    st.subheader("🎯 Objectif du Projet")
    st.markdown(
        """
        Cette application estime le niveau de performance académique d'un étudiant selon **trois classes**
        alignées sur le système de notation à 20 points :
        - 🔴 **Faible ($G_3 < 10/20$)** : Risque d'échec ou de rattrapage.
        - 🟠 **Moyen ($10 \\le G_3 \\le 13/20$)** : Validation standard (Passable / Assez bien).
        - 🟢 **Élevé ($G_3 \\ge 14/20$)** : Excellence académique (Bien / Très bien).
        """
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Cohorte Principale (Maths)", "395 élèves", "33 attributs")
    col2.metric("Cohorte Secondaire (Portugais)", "649 élèves", "33 attributs")
    col3.metric("Modèles Comparés", "3 familles", "LogReg, RF, GB")
    col4.metric("Temps d'Inférence Cible", "< 3 secondes", "Temps réel")

    st.subheader("🧭 Navigation")
    st.markdown(
        """
        Utilisez le menu latéral à gauche pour explorer :
        1. **🔮 Prédiction Individuelle** : Saisir un profil étudiant (avec validation stricte des entrées), obtenir la classe prédite, les probabilités et les facteurs explicatifs.
        2. **📊 Exploration des Données (EDA)** : Consulter les statistiques descriptives, les distributions et les corrélations.
        3. **📈 Synthèse & Comparatif Modèles** : Comparer les 5 métriques d'évaluation, les matrices de confusion, l'importance des variables et les limites du modèle.
        """
    )


def page_prediction() -> None:
    st.title("🔮 Simulateur de Prédiction Individuelle")
    st.markdown("Renseignez les indicateurs d'un étudiant pour estimer son niveau de performance académique.")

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
                school = st.selectbox("Établissement", ["GP", "MS"], format_func=lambda x: "Gabriel Pereira (GP)" if x == "GP" else "Mousinho da Silveira (MS)")
                studytime = st.selectbox("Temps d'étude hebdomadaire", [1, 2, 3, 4], index=1, format_func=lambda x: {1: "1 (< 2h)", 2: "2 (2 à 5h)", 3: "3 (5 à 10h)", 4: "4 (> 10h)"}[x])
                failures = st.number_input("Échecs scolaires antérieurs (0 à 4)", min_value=-1, max_value=10, value=0, step=1, help="Plage valide : 0 à 4")
            with c2:
                absences = st.number_input("Nombre d'absences (0 à 93)", min_value=-5, max_value=150, value=4, step=1, help="Plage valide : 0 à 93")
                schoolsup = st.selectbox("Soutien scolaire de l'école", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                paid = st.selectbox("Cours particuliers payants", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
            with c3:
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
                sex = st.selectbox("Sexe", ["F", "M"], format_func=lambda x: "Féminin (F)" if x == "F" else "Masculin (M)")
                age = st.number_input("Âge (15 à 22 ans)", min_value=10, max_value=35, value=17, step=1, help="Plage valide : 15 à 22")
                address = st.selectbox("Milieu d'habitation", ["U", "R"], format_func=lambda x: "Urbain (U)" if x == "U" else "Rural (R)")
                famsize = st.selectbox("Taille de la famille", ["GT3", "LE3"], format_func=lambda x: "> 3 personnes (GT3)" if x == "GT3" else "≤ 3 personnes (LE3)")
            with c2:
                Pstatus = st.selectbox("Statut des parents", ["T", "A"], format_func=lambda x: "Vivent ensemble (T)" if x == "T" else "Séparés (A)")
                Medu = st.selectbox("Niveau d'études de la mère", [0, 1, 2, 3, 4], index=3, format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                Fedu = st.selectbox("Niveau d'études du père", [0, 1, 2, 3, 4], index=2, format_func=lambda x: {0: "0 (Aucun)", 1: "1 (Primaire)", 2: "2 (Collège)", 3: "3 (Lycée)", 4: "4 (Supérieur)"}[x])
                guardian = st.selectbox("Tuteur légal", ["mother", "father", "other"], format_func=lambda x: {"mother": "Mère", "father": "Père", "other": "Autre"}[x])
            with c3:
                Mjob = st.selectbox("Profession de la mère", ["services", "teacher", "health", "at_home", "other"])
                Fjob = st.selectbox("Profession du père", ["other", "services", "teacher", "health", "at_home"])
                reason = st.selectbox("Raison du choix de l'école", ["course", "home", "reputation", "other"])
                famsup = st.selectbox("Soutien éducatif familial", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")

        with tab3:
            c1, c2, c3 = st.columns(3)
            with c1:
                nursery = st.selectbox("A fréquenté la maternelle", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                internet = st.selectbox("Accès Internet à domicile", ["yes", "no"], format_func=lambda x: "Oui" if x == "yes" else "Non")
                romantic = st.selectbox("En couple (relation amoureuse)", ["no", "yes"], format_func=lambda x: "Oui" if x == "yes" else "Non")
            with c2:
                famrel = st.slider("Qualité des relations familiales (1 à 5)", 1, 5, 4)
                freetime = st.slider("Temps libre après l'école (1 à 5)", 1, 5, 3)
                goout = st.slider("Sorties avec des amis (1 à 5)", 1, 5, 3)
            with c3:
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
    st.title("📊 Analyse Exploratoire des Données (EDA)")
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
    st.title("📈 Synthèse, Comparatif des Modèles & Limites")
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
    st.sidebar.image("https://img.icons8.com/fluency/96/graduation-cap.png", width=64)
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
