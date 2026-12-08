"""
Interactive 2027 UI Components & Plotly Telemetry Visualizations.
Uses crisp inline SVGs, GPU-composited animations, and dark glassmorphic Plotly themes.
"""

from typing import Any, Dict, List
import html
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components


# ── Crisp Inline SVG Icons (Lucide-style, zero raw emojis) ───────────────────
ICONS: Dict[str, str] = {
    "brain": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/>'
        '<path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/>'
        '<path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/><path d="M17.599 6.5a3 3 0 0 0 .399-1.375"/>'
        '<path d="M6.003 5.125A3 3 0 0 0 6.401 6.5"/><path d="M3.477 10.896a4 4 0 0 1 .585-.396"/>'
        '<path d="M19.938 10.5a4 4 0 0 1 .585.396"/><path d="M6 18a4 4 0 0 1-1.967-.516"/>'
        '<path d="M19.967 17.484A4 4 0 0 1 18 18"/></svg>'
    ),
    "sparkles": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>'
        '<path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>'
    ),
    "chart": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>'
    ),
    "layers": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
        '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>'
    ),
    "shield": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="M12 8v4"/><path d="M12 16h.01"/></svg>'
    ),
    "target": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>'
    ),
    "compass": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>'
    ),
    "cpu": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        '<rect width="16" height="16" x="4" y="4" rx="2"/><rect width="6" height="6" x="9" y="9" rx="1"/>'
        '<path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M2 9h2"/>'
        '<path d="M20 15h2"/><path d="M20 9h2"/><path d="M9 2v2"/><path d="M9 20v2"/></svg>'
    ),
}


def render_section_title(icon_key: str, title: str) -> None:
    svg = ICONS.get(icon_key, ICONS["sparkles"])
    st.markdown(
        f'<div class="section-title-row">{svg}<h2>{html.escape(title)}</h2></div>',
        unsafe_allow_html=True,
    )


def render_page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <header class="page-heading-2027 anim-enter">
            <div class="eyebrow-pill"><span class="live-dot"></span>{html.escape(eyebrow)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(description)}</p>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_ethical_notice() -> None:
    st.markdown(
        f"""
        <div class="ethical-banner anim-enter anim-delay-1" role="note" aria-label="Avertissement déontologique">
            {ICONS["shield"]}
            <div>
                <strong style="color:#FDE68A;">Avertissement déontologique et indicatif :</strong>
                Les prédictions générées par cette plateforme sont <strong>strictement indicatives</strong>.
                Elles servent à explorer les capacités et limites du Machine Learning pour le repérage précoce
                et le tutorat pédagogique — jamais pour évaluer, classer ou orienter de vrais étudiants.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Autonomous Self-Playing 2027 Showcase (Home Page) ────────────────────────
def render_autonomous_pipeline_showcase() -> None:
    """
    Bespoke self-playing 3-step ML workflow showcase (Problem -> AI Engine -> Outcome)
    with interactive step pills, Pause/Play control, and prefers-reduced-motion support.
    """
    showcase_html = """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
    <meta charset="utf-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap');
      * { box-sizing: border-box; margin: 0; padding: 0; }
      body {
        background: transparent;
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        color: #F8FAFC;
        overflow: hidden;
      }
      .shell {
        border-radius: 18px;
        border: 1px solid rgba(148, 163, 184, 0.16);
        background: linear-gradient(145deg, rgba(13, 19, 34, 0.92), rgba(7, 11, 22, 0.96));
        padding: 20px 22px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
      }
      .topbar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        margin-bottom: 18px;
      }
      .pills {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }
      .pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 13px;
        border-radius: 999px;
        border: 1px solid rgba(148, 163, 184, 0.18);
        background: rgba(255, 255, 255, 0.03);
        color: #94A3B8;
        font-size: 12.5px;
        font-weight: 600;
        cursor: pointer;
        transition: transform 180ms ease, border-color 200ms ease, color 200ms ease, background 200ms ease;
      }
      .pill:hover { border-color: rgba(0, 245, 212, 0.45); color: #F8FAFC; }
      .pill.active {
        background: rgba(0, 245, 212, 0.13);
        border-color: #00F5D4;
        color: #00F5D4;
        box-shadow: 0 0 18px rgba(0, 245, 212, 0.15);
      }
      .pill-num {
        font-family: 'Fira Code', monospace;
        font-size: 11px;
        opacity: 0.85;
      }
      .ctrl-btn {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        border-radius: 999px;
        border: 1px solid rgba(148, 163, 184, 0.2);
        background: rgba(15, 23, 42, 0.8);
        color: #CBD5E1;
        font-family: 'Fira Code', monospace;
        font-size: 11.5px;
        cursor: pointer;
        transition: border-color 180ms ease, color 180ms ease;
      }
      .ctrl-btn:hover { border-color: #00F5D4; color: #00F5D4; }

      .stage {
        position: relative;
        min-height: 185px;
        border-radius: 14px;
        background: rgba(6, 9, 19, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.1);
        padding: 20px;
        overflow: hidden;
      }
      .scene {
        display: none;
        animation: sceneIn 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
      }
      .scene.active { display: grid; grid-template-columns: 1.15fr 1fr; gap: 20px; align-items: center; }
      @keyframes sceneIn {
        from { opacity: 0; transform: translate3d(0, 10px, 0); }
        to { opacity: 1; transform: translate3d(0, 0, 0); }
      }
      @media (prefers-reduced-motion: reduce) {
        .scene { animation: none; }
      }
      .scene-tag {
        font-family: 'Fira Code', monospace;
        font-size: 11px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #00F5D4;
        margin-bottom: 6px;
      }
      .scene-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 8px;
        color: #F8FAFC;
      }
      .scene-desc {
        font-size: 13.5px;
        line-height: 1.6;
        color: #94A3B8;
      }
      .visual-box {
        border-radius: 12px;
        padding: 14px 16px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.14);
      }
      .chip-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 7px;
      }
      .chip {
        padding: 5px 10px;
        border-radius: 8px;
        font-family: 'Fira Code', monospace;
        font-size: 11.5px;
        background: rgba(99, 102, 241, 0.14);
        border: 1px solid rgba(99, 102, 241, 0.3);
        color: #C7D2FE;
      }
      .chip.teal {
        background: rgba(0, 245, 212, 0.12);
        border-color: rgba(0, 245, 212, 0.32);
        color: #5EEAD4;
      }
      .bar-row { margin-bottom: 9px; }
      .bar-row:last-child { margin-bottom: 0; }
      .bar-label {
        display: flex;
        justify-content: space-between;
        font-size: 12px;
        margin-bottom: 4px;
        color: #CBD5E1;
      }
      .bar-track {
        height: 7px;
        border-radius: 999px;
        background: rgba(148, 163, 184, 0.14);
        overflow: hidden;
      }
      .bar-fill {
        height: 100%;
        border-radius: 999px;
        transform-origin: left;
        animation: growBar 0.8s cubic-bezier(0.22, 1, 0.36, 1) both;
      }
      @keyframes growBar {
        from { transform: scaleX(0); }
        to { transform: scaleX(1); }
      }
      .progress-line {
        margin-top: 14px;
        height: 3px;
        border-radius: 999px;
        background: rgba(148, 163, 184, 0.12);
        overflow: hidden;
      }
      .progress-inner {
        height: 100%;
        width: 33.33%;
        background: linear-gradient(90deg, #00F5D4, #6366F1);
        border-radius: 999px;
        transition: transform 350ms cubic-bezier(0.22, 1, 0.36, 1);
      }
      @media (max-width: 680px) {
        .scene.active { grid-template-columns: 1fr; }
      }
    </style>
    </head>
    <body>
      <div class="shell">
        <div class="topbar">
          <div class="pills" role="tablist" aria-label="Étapes du pipeline ML">
            <button class="pill active" data-step="0" role="tab" aria-selected="true">
              <span class="pill-num">01</span> Profil Étudiant
            </button>
            <button class="pill" data-step="1" role="tab" aria-selected="false">
              <span class="pill-num">02</span> Inférence Anti-Fuite
            </button>
            <button class="pill" data-step="2" role="tab" aria-selected="false">
              <span class="pill-num">03</span> Diagnostic & Tutorat
            </button>
          </div>
          <button class="ctrl-btn" id="toggleBtn" type="button">Pause</button>
        </div>

        <div class="stage">
          <div class="scene active" data-scene="0">
            <div>
              <div class="scene-tag">Étape 01 · Capture Multi-Dimensionnelle</div>
              <div class="scene-title">30 indicateurs socio-éducatifs validés</div>
              <div class="scene-desc">
                Temps d'étude, assiduité, parcours antérieur et contexte familial sont contrôlés
                par des bornes strictes avant toute vectorisation.
              </div>
            </div>
            <div class="visual-box">
              <div class="chip-grid">
                <span class="chip teal">studytime = 3 (5-10h)</span>
                <span class="chip">failures = 0</span>
                <span class="chip teal">absences = 2</span>
                <span class="chip">Medu = 4 (Sup.)</span>
                <span class="chip teal">higher = yes</span>
                <span class="chip">internet = yes</span>
              </div>
            </div>
          </div>

          <div class="scene" data-scene="1">
            <div>
              <div class="scene-tag">Étape 02 · Scénario A vs Scénario B</div>
              <div class="scene-title">Modèles Scikit-Learn sans fuite de données</div>
              <div class="scene-desc">
                Le Scénario A exclut G1/G2 pour un repérage dès la rentrée (LogisticRegression),
                tandis que le Scénario B intègre le suivi semestriel (GradientBoosting).
              </div>
            </div>
            <div class="visual-box">
              <div class="bar-row">
                <div class="bar-label"><span>Validation croisée 5-Fold</span><span style="color:#00F5D4">Prêt</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:100%; background:#00F5D4;"></div></div>
              </div>
              <div class="bar-row">
                <div class="bar-label"><span>StandardScaler + Encodage</span><span style="color:#38BDF8">100%</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:100%; background:#38BDF8;"></div></div>
              </div>
              <div class="bar-row">
                <div class="bar-label"><span>Latence d'inférence</span><span style="color:#34D399">&lt; 25 ms</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:92%; background:#34D399;"></div></div>
              </div>
            </div>
          </div>

          <div class="scene" data-scene="2">
            <div>
              <div class="scene-tag">Étape 03 · Explicabilité & Décision</div>
              <div class="scene-title">Probabilités calibrées & facteurs clés</div>
              <div class="scene-desc">
                L'équipe pédagogique visualise la répartition Faible / Moyen / Élevé et les
                leviers d'action prioritaires pour orienter le tutorat.
              </div>
            </div>
            <div class="visual-box">
              <div class="bar-row">
                <div class="bar-label"><span>Élevé (≥ 14/20)</span><span style="color:#34D399">68.4%</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:68.4%; background:#34D399;"></div></div>
              </div>
              <div class="bar-row">
                <div class="bar-label"><span>Moyen (10–13/20)</span><span style="color:#FBBF24">24.1%</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:24.1%; background:#FBBF24;"></div></div>
              </div>
              <div class="bar-row">
                <div class="bar-label"><span>Faible (&lt; 10/20)</span><span style="color:#FB7185">7.5%</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:7.5%; background:#FB7185;"></div></div>
              </div>
            </div>
          </div>

          <div class="progress-line"><div class="progress-inner" id="progBar"></div></div>
        </div>
      </div>

      <script>
        (function() {
          const pills = Array.from(document.querySelectorAll('.pill'));
          const scenes = Array.from(document.querySelectorAll('.scene'));
          const progBar = document.getElementById('progBar');
          const toggleBtn = document.getElementById('toggleBtn');
          const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
          let current = 0;
          let playing = !prefersReduced;
          let timer = null;

          function goTo(idx) {
            current = idx % scenes.length;
            pills.forEach((p, i) => {
              p.classList.toggle('active', i === current);
              p.setAttribute('aria-selected', i === current ? 'true' : 'false');
            });
            scenes.forEach((s, i) => s.classList.toggle('active', i === current));
            progBar.style.transform = 'translateX(' + (current * 100) + '%)';
          }

          function startLoop() {
            if (timer) clearInterval(timer);
            timer = setInterval(() => {
              if (playing) goTo(current + 1);
            }, 3600);
          }

          function syncButton() {
            toggleBtn.textContent = playing ? 'Pause' : 'Lecture';
          }

          pills.forEach((pill, i) => {
            pill.addEventListener('click', () => {
              goTo(i);
            });
          });

          toggleBtn.addEventListener('click', () => {
            playing = !playing;
            syncButton();
          });

          function syncFrameHeight() {
            try {
              if (window.frameElement) {
                const h = document.body.scrollHeight + 8;
                window.frameElement.style.height = h + 'px';
                if (window.frameElement.parentElement) {
                  window.frameElement.parentElement.style.height = h + 'px';
                }
              }
            } catch (e) {}
          }

          const origGoTo = goTo;
          goTo = function(idx) {
            origGoTo(idx);
            requestAnimationFrame(syncFrameHeight);
          };

          window.addEventListener('resize', syncFrameHeight);
          syncButton();
          syncFrameHeight();
          if (playing) startLoop();
        })();
      </script>
    </body>
    </html>
    """
    components.html(showcase_html, height=340, scrolling=False)


# ── Animated SVG Radial Gauge & Telemetry Card (Prediction Page) ─────────────
def render_prediction_telemetry(result: Dict[str, Any], scenario_choice: str) -> None:
    cls_info = result["class_info"]
    probs: Dict[str, float] = result["probabilities"]
    top_prob = max(probs.values()) * 100.0
    color_map = {
        "faible": "#FB7185",
        "moyen": "#FBBF24",
        "élevé": "#34D399",
    }
    accent = color_map.get(cls_info["key"], "#00F5D4")
    scenario_lbl = "Scénario A · Détection Précoce" if scenario_choice == "early" else "Scénario B · Suivi Semestriel"

    bars_html = ""
    for label, p in probs.items():
        pct = p * 100.0
        bar_col = "#34D399" if "Élevé" in label else ("#FBBF24" if "Moyen" in label else "#FB7185")
        bars_html += f"""
        <div class="prob-row">
          <div class="prob-head">
            <span>{html.escape(label)}</span>
            <span class="prob-val" style="color:{bar_col}">{pct:.1f}%</span>
          </div>
          <div class="prob-track">
            <div class="prob-fill" style="width:{pct:.1f}%; background:{bar_col};"></div>
          </div>
        </div>
        """

    telemetry_html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
    <meta charset="utf-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@500;700&family=Plus+Jakarta+Sans:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap');
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{
        background: transparent;
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        color: #F8FAFC;
      }}
      .grid {{
        display: grid;
        grid-template-columns: 1.15fr 1fr;
        gap: 18px;
      }}
      .panel {{
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(13, 19, 34, 0.92), rgba(7, 11, 22, 0.96));
        border: 1px solid rgba(148, 163, 184, 0.16);
        padding: 20px;
        box-shadow: 0 18px 44px rgba(0, 0, 0, 0.4);
      }}
      .hero-res {{
        display: flex;
        align-items: center;
        gap: 20px;
      }}
      .gauge-wrap {{
        position: relative;
        width: 118px;
        height: 118px;
        flex-shrink: 0;
      }}
      svg.gauge {{ width: 118px; height: 118px; transform: rotate(-90deg); }}
      .gauge-bg {{ fill: none; stroke: rgba(148, 163, 184, 0.14); stroke-width: 9; }}
      .gauge-fg {{
        fill: none;
        stroke: {accent};
        stroke-width: 9;
        stroke-linecap: round;
        stroke-dasharray: 314.16;
        stroke-dashoffset: 314.16;
        animation: drawRing 1.05s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        filter: drop-shadow(0 0 8px {accent});
      }}
      @keyframes drawRing {{
        to {{ stroke-dashoffset: {314.16 * (1 - top_prob / 100.0):.2f}; }}
      }}
      .gauge-center {{
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: 'Fira Code', monospace;
      }}
      .gauge-pct {{ font-size: 21px; font-weight: 700; color: {accent}; }}
      .gauge-sub {{ font-size: 10px; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.08em; }}
      .badge {{
        display: inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        font-family: 'Fira Code', monospace;
        font-size: 11px;
        background: rgba(0, 245, 212, 0.1);
        border: 1px solid rgba(0, 245, 212, 0.28);
        color: #00F5D4;
        margin-bottom: 8px;
      }}
      .res-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 21px;
        font-weight: 700;
        color: {accent};
        margin-bottom: 6px;
      }}
      .res-meta {{
        font-family: 'Fira Code', monospace;
        font-size: 12px;
        color: #94A3B8;
        margin-bottom: 10px;
      }}
      .res-advice {{
        font-size: 13.5px;
        line-height: 1.55;
        color: #CBD5E1;
      }}
      .prob-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 15px;
        font-weight: 700;
        margin-bottom: 14px;
        color: #F8FAFC;
      }}
      .prob-row {{ margin-bottom: 12px; }}
      .prob-row:last-child {{ margin-bottom: 0; }}
      .prob-head {{
        display: flex;
        justify-content: space-between;
        font-size: 13px;
        margin-bottom: 5px;
        color: #CBD5E1;
      }}
      .prob-val {{ font-family: 'Fira Code', monospace; font-weight: 700; }}
      .prob-track {{
        height: 9px;
        border-radius: 999px;
        background: rgba(148, 163, 184, 0.14);
        overflow: hidden;
      }}
      .prob-fill {{
        height: 100%;
        border-radius: 999px;
        transform-origin: left;
        animation: barGrow 0.85s cubic-bezier(0.22, 1, 0.36, 1) both;
      }}
      @keyframes barGrow {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .gauge-fg {{ animation: none; stroke-dashoffset: {314.16 * (1 - top_prob / 100.0):.2f}; }}
        .prob-fill {{ animation: none; }}
      }}
      @media (max-width: 720px) {{
        .grid {{ grid-template-columns: 1fr; }}
        .hero-res {{ flex-direction: column; align-items: flex-start; }}
      }}
    </style>
    </head>
    <body>
      <div class="grid">
        <div class="panel">
          <div class="hero-res">
            <div class="gauge-wrap">
              <svg class="gauge" viewBox="0 0 118 118" aria-label="Confiance du modèle">
                <circle class="gauge-bg" cx="59" cy="59" r="50"></circle>
                <circle class="gauge-fg" cx="59" cy="59" r="50"></circle>
              </svg>
              <div class="gauge-center">
                <span class="gauge-pct">{top_prob:.0f}%</span>
                <span class="gauge-sub">Confiance</span>
              </div>
            </div>
            <div>
              <span class="badge">{html.escape(scenario_lbl)}</span>
              <div class="res-title">{html.escape(cls_info['label'])}</div>
              <div class="res-meta">{html.escape(result['model_name'])} · {result['inference_time_ms']} ms</div>
              <div class="res-advice">{html.escape(cls_info['advice'])}</div>
            </div>
          </div>
        </div>
        <div class="panel">
          <div class="prob-title">Distribution des probabilités</div>
          {bars_html}
        </div>
      </div>
      <script>
        (function() {{
          function syncH() {{
            try {{
              if (window.frameElement) {{
                const h = document.body.scrollHeight + 8;
                window.frameElement.style.height = h + 'px';
                if (window.frameElement.parentElement) {{
                  window.frameElement.parentElement.style.height = h + 'px';
                }}
              }}
            }} catch (e) {{}}
          }}
          window.addEventListener('resize', syncH);
          syncH();
        }})();
      </script>
    </body>
    </html>
    """
    components.html(telemetry_html, height=275, scrolling=False)


# ── Plotly 2027 Dark Glassmorphic Theme Helpers ──────────────────────────────
def _style_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(13, 19, 34, 0.65)",
        plot_bgcolor="rgba(6, 9, 19, 0.55)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#E2E8F0", size=12),
        margin=dict(l=36, r=24, t=48, b=36),
        title_font=dict(family="Space Grotesk, sans-serif", size=16, color="#F8FAFC"),
        legend=dict(
            bgcolor="rgba(13, 19, 34, 0.75)",
            bordercolor="rgba(148, 163, 184, 0.16)",
            borderwidth=1,
        ),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.1)", zerolinecolor="rgba(148, 163, 184, 0.15)"),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.1)", zerolinecolor="rgba(148, 163, 184, 0.15)"),
    )
    return fig


def plot_g3_distribution(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Histogram(
            x=df["G3"],
            nbinsx=21,
            marker=dict(
                color="#00F5D4",
                line=dict(color="#060913", width=1.2),
                opacity=0.85,
            ),
            name="Effectif",
            hovertemplate="Note G3 : %{x}/20<br>Étudiants : %{y}<extra></extra>",
        )
    )
    fig.add_vline(
        x=9.5,
        line_dash="dash",
        line_color="#FB7185",
        annotation_text="Seuil Faible (<10)",
        annotation_position="top left",
        annotation_font=dict(color="#FDA4AF", size=11),
    )
    fig.add_vline(
        x=13.5,
        line_dash="dash",
        line_color="#34D399",
        annotation_text="Seuil Élevé (≥14)",
        annotation_position="top right",
        annotation_font=dict(color="#6EE7B7", size=11),
    )
    fig.update_layout(title="Distribution des notes finales (G3 / 20)", xaxis_title="Note G3", yaxis_title="Nombre d'étudiants")
    return _style_plotly(fig, height=370)


def plot_class_balance(df: pd.DataFrame) -> go.Figure:
    target_col = "target" if "target" in df.columns else "performance_class"
    if target_col in df.columns:
        series = df[target_col]
    else:
        series = df["G3"].apply(lambda g: "faible" if g < 10 else ("moyen" if g < 14 else "élevé"))
    counts = series.value_counts().reindex(["faible", "moyen", "élevé"]).fillna(0)
    labels = ["Faible (<10)", "Moyen (10–13)", "Élevé (≥14)"]
    colors = ["#FB7185", "#FBBF24", "#34D399"]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=counts.values,
                hole=0.58,
                marker=dict(colors=colors, line=dict(color="#060913", width=2)),
                textinfo="label+percent",
                hovertemplate="%{label}<br>Effectif : %{value} (%{percent})<extra></extra>",
            )
        ]
    )
    fig.update_layout(title="Répartition des 3 classes de performance")
    return _style_plotly(fig, height=370)


def plot_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
    cols = [c for c in ["G3", "G2", "G1", "failures", "studytime", "Medu", "Fedu", "absences", "goout", "Dalc", "Walc", "age"] if c in df.columns]
    corr = df[cols].corr().round(2)
    fig = px.imshow(
        corr,
        text_auto=True,
        color_continuous_scale=[[0.0, "#FB7185"], [0.5, "#0D1322"], [1.0, "#00F5D4"]],
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="Matrice de corrélation de Pearson (détection du Data Leakage G1/G2)",
    )
    return _style_plotly(fig, height=440)


def plot_key_driver_box(df: pd.DataFrame, feature: str, title: str) -> go.Figure:
    fig = px.box(
        df,
        x=feature,
        y="G3",
        color=feature,
        color_discrete_sequence=["#00F5D4", "#38BDF8", "#6366F1", "#FBBF24", "#FB7185"],
        title=title,
    )
    fig.update_layout(showlegend=False, xaxis_title=feature, yaxis_title="Note finale G3 (/20)")
    return _style_plotly(fig, height=360)


def plot_model_comparison(df_comp: pd.DataFrame) -> go.Figure:
    df_plot = df_comp.copy()
    df_plot["label"] = df_plot["Modèle"] + " (" + df_plot["scenario_key"].map({"early": "Scénario A", "full": "Scénario B"}) + ")"
    fig = go.Figure()
    metrics = [
        ("Accuracy", "#00F5D4"),
        ("Précision (Macro)", "#38BDF8"),
        ("Rappel (Macro)", "#6366F1"),
        ("F1-Score (Macro)", "#34D399"),
    ]
    for col, color in metrics:
        fig.add_trace(
            go.Bar(
                name=col,
                x=df_plot["label"],
                y=df_plot[col],
                marker_color=color,
                hovertemplate="%{x}<br>" + col + " : %{y:.4f}<extra></extra>",
            )
        )
    fig.update_layout(
        barmode="group",
        title="Comparatif Multi-Métriques — Scénario A (Sans G1/G2) vs Scénario B (Avec G1/G2)",
        yaxis=dict(range=[0, 1.05], title="Score (0 à 1)"),
        xaxis_title="Modèle & Scénario",
    )
    return _style_plotly(fig, height=420)


def plot_confusion_matrix_plotly(cm: List[List[int]], class_names: List[str], title: str) -> go.Figure:
    fig = px.imshow(
        cm,
        x=class_names,
        y=class_names,
        text_auto=True,
        color_continuous_scale=[[0.0, "#0D1322"], [0.5, "#4F46E5"], [1.0, "#00F5D4"]],
        title=title,
        labels=dict(x="Classe prédite", y="Classe réelle", color="Effectif"),
    )
    return _style_plotly(fig, height=360)


def plot_feature_importance(top_features: List[Dict[str, Any]], title: str) -> go.Figure:
    top_n = list(reversed(top_features[:12]))
    fig = go.Figure(
        go.Bar(
            x=[f["importance"] for f in top_n],
            y=[f["feature"] for f in top_n],
            orientation="h",
            marker=dict(
                color=[f["importance"] for f in top_n],
                colorscale=[[0, "#6366F1"], [1, "#00F5D4"]],
            ),
            hovertemplate="%{y} : %{x:.4f}<extra></extra>",
        )
    )
    fig.update_layout(title=title, xaxis_title="Importance relative", yaxis_title="Variable")
    return _style_plotly(fig, height=400)
