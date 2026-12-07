"""
Generates the defense PowerPoint presentation (Week 7 deliverable):
reports/presentation_soutenance_pfa.pptx
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_PPTX = os.path.join(ROOT_DIR, "reports", "presentation_soutenance_pfa.pptx")
FIG_DIR = os.path.join(ROOT_DIR, "reports", "figures")

PRIMARY = RGBColor(15, 76, 129)     # EMSI deep blue
ACCENT = RGBColor(16, 185, 129)     # Emerald green
DARK = RGBColor(30, 41, 59)         # Slate dark
MUTED = RGBColor(100, 116, 139)     # Slate gray


def add_title_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Système de Prédiction des Performances Académiques par Machine Learning"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = PRIMARY

    sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(3.4), Inches(11.7), Inches(2.5))
    stf = sub_box.text_frame
    stf.word_wrap = True
    lines = [
        ("Projet de Fin d'Année (PFA) — 2025/2026", 20, True, ACCENT),
        ("École Marocaine des Sciences de l'Ingénieur (EMSI) | Filière DSIC — 5ème Année", 16, False, DARK),
        ("", 12, False, DARK),
        ("Présenté par : Amchich El mehdi", 16, True, DARK),
        ("Encadrante académique : Mme FARIS SOPHIA", 16, False, MUTED),
    ]
    for i, (txt, sz, bold, col) in enumerate(lines):
        par = stf.paragraphs[0] if i == 0 else stf.add_paragraph()
        par.text = txt
        par.font.size = Pt(sz)
        par.font.bold = bold
        par.font.color.rgb = col
        par.space_after = Pt(6)


def add_bullets_slide(prs, title, bullets, footer="PFA EMSI 2025/2026 — Amchich El mehdi"):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    tbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.1), Inches(0.8))
    p = tbox.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = PRIMARY

    bbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(11.7), Inches(5.4))
    tf = bbox.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.text = f"• {b}"
        par.font.size = Pt(17)
        par.font.color.rgb = DARK
        par.space_after = Pt(12)

    fbox = slide.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12.1), Inches(0.4))
    fp = fbox.text_frame.paragraphs[0]
    fp.text = footer
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED
    fp.alignment = PP_ALIGN.RIGHT


def add_image_slide(prs, title, subtitle, img_filename):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    tbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.7))
    p = tbox.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = PRIMARY

    sbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.95), Inches(12.1), Inches(0.5))
    sp = sbox.text_frame.paragraphs[0]
    sp.text = subtitle
    sp.font.size = Pt(14)
    sp.font.color.rgb = MUTED

    img_path = os.path.join(FIG_DIR, img_filename)
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(0.7), Inches(1.5), width=Inches(11.9))


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title
    add_title_slide(prs)

    # Slide 2: Context & Problem Statement
    add_bullets_slide(
        prs,
        "1. Contexte, Problématique & Objectifs",
        [
            "Problématique : Comment estimer de manière fiable le niveau académique d'un étudiant à partir d'indicateurs simples, et quelles sont les limites de cette estimation ?",
            "Objectif général : Concevoir un système de classification supervisée à 3 classes (Faible < 10, Moyen 10–13, Élevé ≥ 14) intégré dans une application web.",
            "Architecture en 4 couches : Données (UCI) → Prétraitement & ML (Scikit-Learn) → Validation & Inférence → Interface Streamlit.",
            "Cadre éthique strict : outil purement indicatif et exploratoire (aucun jugement ni orientation automatique).",
        ],
    )

    # Slide 3: Dataset & Preprocessing
    add_bullets_slide(
        prs,
        "2. Jeu de Données & Prétraitement (Semaine 2)",
        [
            "Dataset public : UCI Student Performance (Cortez & Silva, 2008) — Mathématiques (395 élèves, 33 variables) & Portugais (649 élèves).",
            "Qualité des données : 0 valeur manquante, 0 doublon détecté.",
            "Cible à 3 classes (Maths) : Faible (32.9%, n=130), Moyen (41.8%, n=165), Élevé (25.3%, n=100) — ratio 1.65x.",
            "Encodage & Split : Binaire (0/1) pour 13 variables, One-Hot Encoding (drop_first=True) pour 4 nominales, split stratifié 80/20 (316 Train / 79 Test).",
            "Gestion du Data Leakage : Séparation stricte en Scénario A (Sans G1/G2) et Scénario B (Avec G1/G2).",
        ],
    )

    # Slide 4: EDA Distributions
    add_image_slide(
        prs,
        "3. Analyse Exploratoire — Distribution de G3 & Classes",
        "Seuils académiques (10 et 14/20) et équilibre des classes sur Mathématiques et Portugais",
        "01_distribution_g3_et_classes.png",
    )

    # Slide 5: EDA Correlations
    add_image_slide(
        prs,
        "4. Analyse Exploratoire — Corrélations & Data Leakage",
        "G2 (r=0.90) et G1 (r=0.80) dominent G3 ; hors G1/G2, failures (r=-0.36) et Medu (r=+0.22) sont les plus corrélés",
        "02_matrice_correlation.png",
    )

    # Slide 6: EDA Key Relationships
    add_image_slide(
        prs,
        "5. Impact des Variables Clés & Anomalie G3 = 0",
        "Hors 38 cas G3=0 (absences=0), l'absentéisme corrèle négativement avec la note (r=-0.21)",
        "03_impact_variables_cles.png",
    )

    # Slide 7: Modeling & Evaluation Results
    add_image_slide(
        prs,
        "6. Comparatif des Modèles — Scénario A vs Scénario B",
        "Validation croisée 5-Fold + GridSearchCV : LogisticRegression (A: Acc=0.47, F1=0.45) vs GradientBoosting (B: Acc=0.90, F1=0.90)",
        "06_comparatif_modeles.png",
    )

    # Slide 8: Confusion Matrices & Feature Importance
    add_image_slide(
        prs,
        "7. Matrices de Confusion & Importance des Variables",
        "Interprétabilité : failures, schoolsup, higher et absences guident le Scénario A ; G2 capte 89.9% du Scénario B",
        "08_importance_variables.png",
    )

    # Slide 9: Streamlit App & Tests
    add_bullets_slide(
        prs,
        "8. Application Web Streamlit & Validation (Semaine 6)",
        [
            "Interface multi-pages (app.py) : Accueil, Simulateur de Prédiction (Scénarios A & B), Exploration EDA, Benchmark & Limites.",
            "Validation stricte des saisies (src/inference.py) : rejet des champs vides ou hors plage avec message d'erreur explicite.",
            "Performance temps réel : latence d'inférence < 100 ms (contrainte < 3 s respectée).",
            "Tests automatisés (tests/test_app_and_pipeline.py) : 9/9 tests unitaires et d'intégration réussis en 1.34 s + test HTTP 200 Streamlit.",
        ],
    )

    # Slide 10: Limitations & Conclusion
    add_bullets_slide(
        prs,
        "9. Limites du Modèle, Éthique & Conclusion (Semaine 7)",
        [
            "Taille et représentativité : 395 élèves issus de deux lycées portugais (2008) ; généralisation limitée sans données locales.",
            "Plafond prédictif sans notes : un F1-Macro de 0.45 sans G1/G2 montre que les facteurs socio-démographiques seuls n'expliquent pas tout.",
            "Biais de causalité inverse : le soutien scolaire (schoolsup) est attribué a posteriori aux élèves déjà en difficulté.",
            "Éthique : prédiction strictement indicative, jamais utilisée pour noter, classer ou orienter de vrais étudiants.",
            "Perspectives : intégration de données d'assiduité continue et validation sur une cohorte EMSI anonymisée.",
        ],
    )

    prs.save(OUT_PPTX)
    print(f"[OK] Saved PowerPoint presentation (10 slides) to: {OUT_PPTX}")


if __name__ == "__main__":
    main()
