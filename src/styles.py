"""
Design System 2027 — CSS tokens, glassmorphism, GPU-composited animations,
and responsive layout overrides for Streamlit.
"""

import streamlit as st


def apply_2027_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

        :root {
            --bg-void: #060913;
            --bg-surface: rgba(13, 19, 34, 0.74);
            --bg-surface-solid: #0D1322;
            --bg-elevated: rgba(21, 30, 52, 0.88);
            --border-glass: rgba(148, 163, 184, 0.14);
            --border-glow: rgba(0, 245, 212, 0.42);
            --accent-teal: #00F5D4;
            --accent-indigo: #6366F1;
            --accent-cyan: #38BDF8;
            --text-primary: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
            --status-low: #FB7185;
            --status-mid: #FBBF24;
            --status-high: #34D399;
            --font-sans: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-display: 'Space Grotesk', 'Plus Jakarta Sans', sans-serif;
            --font-mono: 'Fira Code', monospace;
            --radius-lg: 1.15rem;
            --radius-md: 0.85rem;
            --radius-sm: 0.6rem;
        }

        /* ── Global Canvas & Ambient Aurora Mesh ── */
        html, body, .stApp {
            font-family: var(--font-sans);
            color: var(--text-primary);
            background-color: var(--bg-void);
            overflow-x: hidden;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(ellipse 80% 50% at 15% -10%, rgba(99, 102, 241, 0.18), transparent 60%),
                radial-gradient(ellipse 65% 45% at 88% 8%, rgba(0, 245, 212, 0.13), transparent 55%),
                radial-gradient(ellipse 60% 50% at 50% 105%, rgba(56, 189, 248, 0.10), transparent 60%),
                var(--bg-void);
            background-attachment: fixed;
        }

        /* Hide default Streamlit footer & menu clutter while keeping sidebar toggle */
        #MainMenu, footer, [data-testid="stStatusWidget"] {
            visibility: hidden;
            height: 0;
        }
        [data-testid="stHeader"] {
            background: rgba(6, 9, 19, 0.55);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-bottom: 1px solid rgba(148, 163, 184, 0.06);
        }

        /* ── Typography ── */
        h1, h2, h3, h4 {
            font-family: var(--font-display);
            color: var(--text-primary);
            letter-spacing: -0.025em;
        }
        p, li, span, label {
            font-family: var(--font-sans);
        }

        /* ── Keyframes (GPU-composited only: transform, opacity) ── */
        @keyframes fadeUpIn {
            from {
                opacity: 0;
                transform: translate3d(0, 16px, 0);
            }
            to {
                opacity: 1;
                transform: translate3d(0, 0, 0);
            }
        }
        @keyframes pulseGlow {
            0%, 100% {
                opacity: 0.7;
                transform: scale(1);
            }
            50% {
                opacity: 1;
                transform: scale(1.18);
            }
        }
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        .anim-enter {
            animation: fadeUpIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
        }
        .anim-delay-1 { animation-delay: 0.06s; }
        .anim-delay-2 { animation-delay: 0.12s; }
        .anim-delay-3 { animation-delay: 0.18s; }
        .anim-delay-4 { animation-delay: 0.24s; }

        @media (prefers-reduced-motion: reduce) {
            .anim-enter, .anim-delay-1, .anim-delay-2, .anim-delay-3, .anim-delay-4 {
                animation: none !important;
                opacity: 1 !important;
                transform: none !important;
            }
            .live-dot {
                animation: none !important;
            }
        }

        /* ── Sidebar 2027 Glass Rail ── */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(10, 15, 29, 0.96) 0%, rgba(6, 9, 19, 0.98) 100%);
            border-right: 1px solid var(--border-glass);
            backdrop-filter: blur(20px);
        }
        [data-testid="stSidebar"] > div:first-child {
            background: transparent;
            padding-top: 1.25rem;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] > label {
            color: var(--text-muted);
            font-family: var(--font-mono);
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
        }
        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 0.4rem;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            padding: 0.72rem 0.9rem;
            border-radius: var(--radius-sm);
            border: 1px solid transparent;
            background: transparent;
            cursor: pointer;
            transition: transform 180ms ease, background-color 180ms ease, border-color 180ms ease;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: rgba(255, 255, 255, 0.04);
            border-color: var(--border-glass);
            transform: translateX(3px);
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:has([aria-checked="true"]) {
            background: linear-gradient(90deg, rgba(0, 245, 212, 0.14) 0%, rgba(99, 102, 241, 0.08) 100%);
            border-color: rgba(0, 245, 212, 0.38);
            box-shadow: 0 4px 18px rgba(0, 245, 212, 0.08);
        }
        [data-testid="stSidebar"] [role="radiogroup"] label p {
            color: var(--text-primary);
            font-weight: 600;
            font-size: 0.92rem;
        }

        /* ── Main Container ── */
        [data-testid="stMain"] .block-container {
            max-width: 1400px;
            padding-top: 1.8rem;
            padding-bottom: 3.5rem;
        }

        /* ── Glassmorphic Cards & Hero ── */
        .hero-2027 {
            position: relative;
            padding: clamp(1.6rem, 3.5vw, 2.8rem);
            margin-bottom: 1.5rem;
            border-radius: var(--radius-lg);
            background:
                linear-gradient(135deg, rgba(15, 23, 42, 0.88) 0%, rgba(13, 19, 34, 0.72) 100%);
            border: 1px solid var(--border-glass);
            box-shadow:
                0 24px 60px rgba(0, 0, 0, 0.45),
                inset 0 1px 0 rgba(255, 255, 255, 0.07);
            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);
            overflow: hidden;
        }
        .hero-2027::before {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: inherit;
            padding: 1px;
            background: linear-gradient(135deg, rgba(0, 245, 212, 0.35), rgba(99, 102, 241, 0.2), transparent 60%);
            -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            pointer-events: none;
        }
        .eyebrow-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            background: rgba(0, 245, 212, 0.09);
            border: 1px solid rgba(0, 245, 212, 0.28);
            color: var(--accent-teal);
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 1rem;
        }
        .live-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--accent-teal);
            box-shadow: 0 0 10px var(--accent-teal);
            animation: pulseGlow 2.2s ease-in-out infinite;
        }
        .hero-title {
            margin: 0 0 0.85rem;
            font-family: var(--font-display);
            font-size: clamp(1.9rem, 3.8vw, 3.05rem);
            font-weight: 700;
            line-height: 1.1;
            background: linear-gradient(110deg, #FFFFFF 0%, #E2E8F0 55%, #00F5D4 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            max-width: 760px;
            margin: 0 0 1.35rem;
            color: var(--text-secondary);
            font-size: 1.05rem;
            line-height: 1.65;
        }
        .hero-meta-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem 1.4rem;
            padding-top: 1rem;
            border-top: 1px solid rgba(148, 163, 184, 0.12);
            color: var(--text-secondary);
            font-size: 0.85rem;
        }
        .hero-meta-item {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }
        .hero-meta-item strong {
            color: var(--text-primary);
            font-weight: 600;
        }

        /* ── Page Heading (Subpages) ── */
        .page-heading-2027 {
            margin: 0 0 1.6rem;
            padding: 1.35rem 1.6rem;
            border-radius: var(--radius-lg);
            background: var(--bg-surface);
            border: 1px solid var(--border-glass);
            backdrop-filter: blur(16px);
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
        }
        .page-heading-2027 h1 {
            margin: 0;
            font-size: clamp(1.55rem, 2.8vw, 2.2rem);
            line-height: 1.18;
        }
        .page-heading-2027 p {
            margin: 0;
            color: var(--text-secondary);
            font-size: 0.98rem;
            line-height: 1.5;
        }

        /* ── Glass Feature & Grade Cards ── */
        [data-testid="stHorizontalBlock"] {
            align-items: stretch;
        }
        [data-testid="stColumn"] > div,
        [data-testid="stColumn"] [data-testid="stVerticalBlock"],
        [data-testid="stColumn"] [data-testid="stElementContainer"],
        [data-testid="stColumn"] [data-testid="stMarkdownContainer"] {
            height: 100%;
        }
        .glass-card {
            height: 100%;
            min-height: 100%;
            display: flex;
            flex-direction: column;
            padding: 1.35rem;
            border-radius: var(--radius-md);
            background: var(--bg-surface);
            border: 1px solid var(--border-glass);
            backdrop-filter: blur(16px);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
            transition: transform 240ms cubic-bezier(0.22, 1, 0.36, 1),
                        border-color 240ms ease,
                        box-shadow 240ms ease;
        }
        .glass-card code {
            font-family: var(--font-mono);
            font-size: 0.84em;
            padding: 0.14rem 0.42rem;
            border-radius: 0.35rem;
            background: rgba(0, 245, 212, 0.12);
            border: 1px solid rgba(0, 245, 212, 0.25);
            color: #5EEAD4;
        }
        .glass-card:hover {
            transform: translateY(-4px);
            border-color: rgba(0, 245, 212, 0.35);
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38), 0 0 24px rgba(0, 245, 212, 0.08);
        }
        .card-icon-box {
            display: inline-flex;
            width: 2.65rem;
            height: 2.65rem;
            align-items: center;
            justify-content: center;
            border-radius: 0.75rem;
            margin-bottom: 0.9rem;
            background: rgba(0, 245, 212, 0.1);
            border: 1px solid rgba(0, 245, 212, 0.25);
            color: var(--accent-teal);
        }
        .card-icon-box.indigo {
            background: rgba(99, 102, 241, 0.14);
            border-color: rgba(99, 102, 241, 0.32);
            color: #818CF8;
        }
        .card-icon-box.cyan {
            background: rgba(56, 189, 248, 0.12);
            border-color: rgba(56, 189, 248, 0.3);
            color: var(--accent-cyan);
        }
        .glass-card h3 {
            margin: 0 0 0.45rem;
            font-size: 1.06rem;
            font-weight: 650;
            color: var(--text-primary);
        }
        .glass-card p {
            margin: 0;
            color: var(--text-secondary);
            font-size: 0.92rem;
            line-height: 1.6;
        }

        /* ── Grade Tier Cards ── */
        .grade-tier {
            position: relative;
            overflow: hidden;
        }
        .grade-tier::after {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
        }
        .grade-tier.low::after { background: linear-gradient(90deg, #FB7185, #F43F5E); }
        .grade-tier.mid::after { background: linear-gradient(90deg, #FBBF24, #F59E0B); }
        .grade-tier.high::after { background: linear-gradient(90deg, #00F5D4, #34D399); }
        .tier-badge {
            display: inline-block;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 600;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            margin-bottom: 0.65rem;
        }
        .tier-badge.low { background: rgba(251, 113, 133, 0.14); color: #FDA4AF; border: 1px solid rgba(251, 113, 133, 0.3); }
        .tier-badge.mid { background: rgba(251, 191, 36, 0.14); color: #FDE68A; border: 1px solid rgba(251, 191, 36, 0.3); }
        .tier-badge.high { background: rgba(52, 211, 153, 0.14); color: #6EE7B7; border: 1px solid rgba(52, 211, 153, 0.3); }

        /* ── KPI Metric Cards (Custom & Native) ── */
        .kpi-card-2027 {
            padding: 1.15rem 1.25rem;
            border-radius: var(--radius-md);
            background: var(--bg-surface);
            border: 1px solid var(--border-glass);
            backdrop-filter: blur(14px);
            transition: transform 220ms ease, border-color 220ms ease;
        }
        .kpi-card-2027:hover {
            transform: translateY(-2px);
            border-color: rgba(0, 245, 212, 0.3);
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.4rem;
        }
        .kpi-value {
            font-family: var(--font-mono);
            font-size: clamp(1.4rem, 2.1vw, 1.95rem);
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
        }
        .kpi-delta {
            margin-top: 0.35rem;
            font-size: 0.8rem;
            color: var(--accent-teal);
            font-weight: 500;
        }

        [data-testid="stMetric"] {
            padding: 1.1rem;
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-md);
            background: var(--bg-surface);
            backdrop-filter: blur(14px);
        }
        [data-testid="stMetricLabel"] p {
            color: var(--text-secondary);
            font-weight: 600;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] > div,
        [data-testid="stMetricValue"] * {
            font-family: var(--font-mono) !important;
            color: var(--text-primary);
            font-variant-numeric: tabular-nums;
            font-size: clamp(0.88rem, 1.12vw, 1.3rem) !important;
            line-height: 1.25 !important;
            white-space: normal !important;
            overflow-wrap: normal !important;
            word-break: normal !important;
            text-overflow: clip !important;
            overflow: visible !important;
        }
        [data-testid="stMetricDelta"] {
            color: var(--accent-teal);
        }

        /* ── Ethical Notice Banner ── */
        .ethical-banner {
            display: flex;
            align-items: flex-start;
            gap: 0.9rem;
            padding: 1rem 1.2rem;
            margin: 1rem 0 1.4rem;
            border-radius: var(--radius-md);
            background: rgba(251, 191, 36, 0.07);
            border: 1px solid rgba(251, 191, 36, 0.25);
            color: #E2E8F0;
            font-size: 0.9rem;
            line-height: 1.55;
        }
        .ethical-banner svg {
            flex-shrink: 0;
            margin-top: 2px;
            color: #FBBF24;
        }

        /* ── Forms, Inputs, Tabs, Buttons ── */
        [data-testid="stForm"] {
            padding: 1.45rem;
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-lg);
            background: var(--bg-surface);
            backdrop-filter: blur(18px);
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.3);
        }
        .form-column-title {
            margin: 0.25rem 0 0.85rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--border-glass);
            color: var(--accent-teal);
            font-family: var(--font-mono);
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        [data-testid="stTabs"] button[role="tab"] {
            min-height: 3rem;
            color: var(--text-secondary);
            font-weight: 600;
            transition: color 180ms ease;
        }
        [data-testid="stTabs"] button[role="tab"]:hover {
            color: var(--text-primary);
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: var(--accent-teal);
        }
        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background-color: var(--accent-teal);
            height: 2px;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div {
            background-color: rgba(15, 23, 42, 0.85);
            border-color: var(--border-glass);
            border-radius: var(--radius-sm);
            color: var(--text-primary);
            min-height: 2.8rem;
        }
        [data-testid="stWidgetLabel"] p {
            color: #CBD5E1;
            font-size: 0.88rem;
            font-weight: 600;
        }

        /* ── Scenario Radio Cards in Main Area ── */
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] {
            gap: 0.85rem;
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label {
            min-height: 3.3rem;
            padding: 0.85rem 1.1rem;
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-md);
            background: var(--bg-surface);
            cursor: pointer;
            transition: border-color 180ms ease, background-color 180ms ease, transform 180ms ease;
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label:hover {
            border-color: rgba(0, 245, 212, 0.35);
            transform: translateY(-1px);
        }
        [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) {
            border-color: var(--accent-teal);
            background: rgba(0, 245, 212, 0.08);
            box-shadow: 0 0 20px rgba(0, 245, 212, 0.1);
        }

        /* ── Primary & Secondary Buttons ── */
        div.stButton > button,
        div[data-testid="stFormSubmitButton"] > button {
            min-height: 2.95rem;
            border-radius: var(--radius-sm);
            font-weight: 650;
            cursor: pointer;
            transition: transform 150ms ease, box-shadow 200ms ease, background-color 200ms ease;
        }
        div.stButton > button:active,
        div[data-testid="stFormSubmitButton"] > button:active {
            transform: scale(0.98);
        }
        div.stButton > button[kind="primary"],
        div[data-testid="stFormSubmitButton"] > button {
            border: 0;
            background: linear-gradient(135deg, #00F5D4 0%, #0EA5E9 100%);
            color: #060913;
            font-weight: 750;
            box-shadow: 0 8px 24px rgba(0, 245, 212, 0.25);
        }
        div.stButton > button[kind="primary"]:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {
            box-shadow: 0 12px 32px rgba(0, 245, 212, 0.4);
            transform: translateY(-1px);
        }
        div.stButton > button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-glass);
            color: var(--text-primary);
        }
        div.stButton > button[kind="secondary"]:hover {
            border-color: var(--accent-teal);
            background: rgba(0, 245, 212, 0.08);
        }

        /* ── DataFrames & Tables ── */
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--border-glass);
            border-radius: var(--radius-md);
            overflow: hidden;
            background: var(--bg-surface-solid);
        }

        /* ── Section Heading Pill ── */
        .section-title-row {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 1.6rem 0 0.9rem;
        }
        .section-title-row h2 {
            margin: 0;
            font-size: 1.32rem;
            font-weight: 700;
        }
        .section-title-row svg {
            color: var(--accent-teal);
        }

        /* ── Focus Visible for Accessibility ── */
        button:focus-visible, input:focus-visible, select:focus-visible, [tabindex]:focus-visible {
            outline: 2px solid var(--accent-teal) !important;
            outline-offset: 2px !important;
        }

        /* ── Responsive Mobile Breakpoints ── */
        @media (max-width: 768px) {
            [data-testid="stMain"] .block-container {
                padding: 1rem 0.85rem 2.2rem;
            }
            .hero-2027 {
                padding: 1.25rem;
            }
            [data-testid="stForm"] {
                padding: 0.95rem;
            }
            [data-testid="stMain"] [data-testid="stRadio"] [role="radiogroup"] {
                flex-direction: column;
            }
            .glass-card, .kpi-card-2027 {
                margin-bottom: 0.65rem;
            }
            .eyebrow-pill {
                font-size: 0.6rem;
                padding: 0.25rem 0.62rem;
                white-space: nowrap;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
