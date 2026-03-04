from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

root = Path(__file__).resolve().parents[2]
src_path = root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from app.components import card, page_header, section  # noqa: E402
from defi.ui import render_defi_analyzer_page  # noqa: E402
from projects.funding_monitor.ui import render_funding_monitor  # noqa: E402
from projects.rvvix.ui import render_rvvix  # noqa: E402


STRINGS = {
    "fr": {
        "page_title": "Portfolio Finance",
        "lang_label": "Langue",
        "nav_label": "Navigation",
        "nav_home": "Accueil",
        "nav_projects": "Projets",
        "nav_defi": "Analyseur DeFi",
        "nav_funding": "Funding Monitor",
        "nav_rvvix": "RVVIX",
        "nav_about": "Qui je suis",
        "refresh": "Actualiser les donnees",
        "home_title": "Constructeur finance - Modelisation | Automatisation | Donnees",
        "home_subtitle": "Je construis des outils prets a la decision pour des equipes finance.",
        "home_subtitle_2": "Livrables Excel et tableaux de bord avec donnees a jour.",
        "home_open_rvvix": "Ouvrir RVVIX",
        "home_view_projects": "Voir les projets",
        "latest_tools": "Dernier outil",
        "rvvix_problem": "Probleme resolu: lecture rapide de la prime de volatilite et des regimes.",
        "rvvix_outputs": "Resultats: monitor.xlsx et alerts.txt",
        "rvvix_tags": ["volatilite", "actions", "risque", "suivi"],
        "tool_back_projects": "Retour aux projets",
        "projects_title": "Projets",
        "projects_subtitle": "Modules disponibles et en préparation.",
        "projects_intro_title": "Introduction",
        "projects_intro_body": (
            "J'ai sélectionné des projets pertinents, réalisables en temps court, pour montrer une démarche "
            "concrète, des idées actionnables et de la proactivité.\n\n"
            "Je suis ouvert à réaliser de petits projets supplémentaires si un dataset est fourni."
        ),
        "projects_rvvix_story_title": "Pourquoi RVVIX",
        "projects_rvvix_story_body": (
            "RVVIX est un outil que j'ai voulu construire car Black-Scholes m'a donné le goût de la finance: "
            "voir une formule qui relie mathématiques, prix et risque est impressionnant.\n\n"
            "J'ai trouvé pertinent de transformer cette intuition en outil de suivi concret."
        ),
        "projects_defi_story_title": "Pourquoi l'analyseur DeFi",
        "projects_defi_story_body": (
            "J'ai construit cet analyseur pour transformer des exports CSV bruts en lecture financiere exploitable: "
            "revenus, soutenabilite, valorisation et scenarios.\n\n"
            "L'objectif est simple: passer rapidement de la donnee a une decision claire."
        ),
        "projects_coming_soon": "Prochain module en preparation.",
        "projects_open_rvvix": "Ouvrir RVVIX",
        "projects_open_funding": "Ouvrir Funding Monitor",
        "projects_open_defi": "Ouvrir l'analyseur DeFi",
        "projects_tools": "Outils",
        "projects_tool_overview": "Presentation de l'outil",
        "projects_defi_tags": ["defi", "valorisation", "soutenabilite", "scenarios"],
        "projects_funding_tags": ["funding", "basis", "futures", "crowding"],
        "defi_problem": "Analyse financiere de protocole DeFi depuis des CSV manuels.",
        "defi_outputs": "Resultats: KPI mensuels, scenarios, note PDF.",
        "funding_problem": "Lecture rapide du crowding long/short via funding et basis sur futures Binance.",
        "funding_outputs": "Sorties: funding_monitor.xlsx et funding_alerts.txt",
        "about_title": "Qui je suis",
        "about_subtitle": "Execution, donnees et finance pour des livrables prets a la decision.",
        "about_pitch": (
            "Recherche active d'un poste en finance d'entreprise: FP&A, controle des couts, "
            "pilotage de la marge et du chiffre d'affaires avec modeles a inducteurs."
        ),
        "about_summary_title": "Resume professionnel",
        "about_summary_b1": "Pilotage finance oriente execution, modelisation et automatisation.",
        "about_summary_b2": "Structuration de KPIs et process pour decisions rapides et fiables.",
        "about_summary_b3": "Approche orientee donnees: analyse d'ecarts, cash-flow, marge et couts.",
        "about_summary_b4": "Conception d'outils de reporting robustes pour equipes multi-fonctions.",
        "about_summary_b5": "Capacite a operer en contexte international et en collaboration a distance.",
        "about_experience": "Experience",
        "about_exp1_title": "Controleur de gestion - Securitas",
        "about_exp1_meta": "Lyon | 24/10/2025 - 30/06/2027 (en cours)",
        "about_exp1_b1": "Controle multi-entites et multi-produits: marge, chiffre d'affaires, couts.",
        "about_exp1_b2": "Analyse des ecarts budgetaires et recommandations actionnables.",
        "about_exp1_b3": "Ameliorations ciblees sur l'acceleration du revenu et la qualite de marge.",
        "about_exp1_b4": "Elimination/normalisation des effets intra-groupe pour une lecture fiable.",
        "about_exp1_b5": "Automatisation du reporting et amelioration continue des process finance.",
        "about_exp2_title": "Stage - Banque de Savoie",
        "about_exp2_meta": "Lyon | 03/2024 - 08/2024",
        "about_exp2_b1": "Application des obligations KYC et verification de conformite documentaire.",
        "about_exp2_b2": "Mise a jour des dossiers clients et suivi des exigences reglementaires.",
        "about_exp2_b3": "Participation aux controles internes et au respect des process.",
        "about_exp3_title": "Sejour long - Australie",
        "about_exp3_meta": "Australie | 2024 - 2025",
        "about_exp3_b1": "6 mois de travail agricole: discipline, autonomie, execution constante.",
        "about_exp3_b2": "Renforcement de l'adaptabilite et de la communication professionnelle en anglais.",
        "about_skills": "Competences",
        "about_hard": "Competences techniques",
        "skill_h1": "Excel, Power Query, Power BI, VBA",
        "skill_h2": "Python (pandas), Power Automate, automatisation de flux de travail",
        "skill_h3": "Modelisation financiere, budget/forecast, controle de gestion, cash-flow, KPI",
        "about_education": "Formation",
        "about_edu_1": "Master Finance d'entreprise (en cours)",
        "about_edu_2": "Licence/Bachelor Finance / Gestion",
        "about_target_title": "Cible de poste",
        "about_target_1": "Planification et analyse financiere (FP&A)",
        "about_target_2": "Controle des couts, marge et chiffre d'affaires",
        "about_target_3": "Pilotage de la performance avec modeles a inducteurs",
        "about_links": "Liens",
        "link_github": "GitHub (a renseigner)",
        "link_linkedin": "LinkedIn (a renseigner)",
        "about_contact_title": "Contact",
        "about_email": "Email: lemonnierevan1@gmail.com",
        "about_phone": "Telephone: 0771160637",
        "photo_title": "Photo profil",
        "photo_uploader": "Importer une photo",
        "photo_help": "PNG/JPG, pour le rendu CV.",
        "photo_placeholder": "Ajoute une photo pour personnaliser la page CV.",
        "rvvix_title": "RV vs VIX (VRP) - Tableau de bord marche",
        "rvvix_caption": "Volatilite realisee 20 jours (RV20), VIX, proxy VRP, regimes et signaux.",
        "refreshing": "Mise a jour des donnees...",
        "updated_at": "Donnees mises a jour a",
        "latest_date": "Derniere date",
        "no_data": "Aucune donnee sur la periode selectionnee.",
        "range_label": "Periode",
        "range_3m": "3M",
        "range_1y": "1Y",
        "range_all": "Tout",
        "snapshot_title": "Etat du jour",
        "charts_title": "Graphiques",
        "tables_title": "Tables",
        "recent_signals": "Signaux non neutres (30 derniers)",
        "extremes_title": "Extremes",
        "today_marker": "Aujourdhui",
        "label_vix": "VIX",
        "label_rv20": "RV20",
        "label_vrp": "VRP",
        "col_date": "Date",
        "col_vix": "VIX",
        "col_rv20": "RV20",
        "col_vrp": "VRP",
        "col_regime": "Regime",
        "col_signal": "Signal",
        "percentile": "Pct",
        "regime": "Regime",
        "signal": "Signal",
        "vix_vs_rv20": "VIX vs RV20",
        "vol_pct": "Vol (%)",
        "series": "Serie",
        "vrp_p10": "VRP P10",
        "vrp_p90": "VRP P90",
        "vrp_with_lines": "VRP avec seuils P10/P90",
        "vol_points": "Points de vol",
        "top10_expensive": "Top 10 protection chere",
        "top10_cheap": "Top 10 protection peu chere",
        "download_csv": "Telecharger le CSV",
        "regime_stress": "stress",
        "regime_normal": "normal",
        "signal_cheap": "protection peu chere",
        "signal_expensive": "protection chere",
        "signal_neutral": "neutre",
        "so_what_title": "Conclusion",
        "so_what_stress_signal": "Stress + signal extrem: reduire le risque rapidement.",
        "so_what_stress": "Regime de stress: renforcer la couverture.",
        "so_what_cheap": "Protection peu chere: opportunite de couverture.",
        "so_what_expensive": "Protection chere: optimiser le budget couverture.",
        "so_what_normal": "Regime normal, signal neutre: posture stable.",
        "rvvix_guide_title": "Guide rapide",
        "rvvix_guide_body": (
            "A quoi sert l'outil: suivre la prime de volatilite implicite par rapport a la volatilite realisee pour prioriser "
            "couverture et risque.\n\n"
            "Comment l'utiliser: selectionner la periode, lire l'etat du jour puis verifier VRP et signaux non neutres.\n\n"
            "Comment lire les donnees: VRP eleve = protection couteuse, VRP faible = protection relativement abordable."
        ),
        "funding_title": "Funding & Basis Crowd Monitor",
        "funding_caption": "Monitoring desk des regimes crowded long/short sur futures Binance.",
        "funding_tags": ["funding", "basis", "crowding", "futures"],
        "funding_guide_title": "Guide rapide",
        "funding_guide_body": (
            "Objectif: detecter les zones de crowding en combinant funding rate et basis bps.\n\n"
            "Lecture: percentiles eleves sur funding+basis => crowded long, percentiles faibles => crowded short.\n\n"
            "Sorties: Excel monitor + fichier d'alertes texte, ecrases a chaque execution."
        ),
        "funding_universe": "Univers",
        "funding_select_symbols": "Symboles",
        "funding_select_warning": "Selectionne au moins un symbole.",
        "funding_chart_symbol": "Symbole pour les graphiques",
        "funding_chart_funding": "Funding history avec seuils P10/P90",
        "funding_chart_basis": "Basis history avec seuils P10/P90",
        "funding_kpi_funding": "Funding",
        "funding_kpi_basis": "Basis",
        "col_symbol": "Symbole",
        "col_funding": "Funding",
        "col_basis": "Basis (bps)",
        "col_funding_pct": "Funding pct",
        "col_basis_pct": "Basis pct",
    },
    "en": {
        "page_title": "Finance Portfolio",
        "lang_label": "Language",
        "nav_label": "Navigation",
        "nav_home": "Home",
        "nav_projects": "Projects",
        "nav_defi": "DeFi Analyzer",
        "nav_funding": "Funding Monitor",
        "nav_rvvix": "RVVIX",
        "nav_about": "About me",
        "refresh": "Refresh data",
        "home_title": "Finance Builder - Modeling | Automation | Data",
        "home_subtitle": "I build decision-ready tools for finance teams.",
        "home_subtitle_2": "Excel deliverables + dashboards with fresh data.",
        "home_open_rvvix": "Open RVVIX",
        "home_view_projects": "View Projects",
        "latest_tools": "Latest tool",
        "rvvix_problem": "Problem solved: quick read of volatility risk premium and regimes.",
        "rvvix_outputs": "Outputs: monitor.xlsx + alerts.txt",
        "rvvix_tags": ["vol", "equities", "risk", "monitoring"],
        "tool_back_projects": "Back to Projects",
        "projects_title": "Projects",
        "projects_subtitle": "Available and upcoming modules.",
        "projects_intro_title": "Introduction",
        "projects_intro_body": (
            "I selected practical, relevant projects that can be shipped quickly to demonstrate proactive execution "
            "and actionable ideas.\n\n"
            "I am open to delivering additional small projects when a dataset is provided."
        ),
        "projects_rvvix_story_title": "Why RVVIX",
        "projects_rvvix_story_body": (
            "I built RVVIX because Black-Scholes originally sparked my interest in finance: "
            "it is impressive to see how a formula connects mathematics, pricing, and risk.\n\n"
            "I wanted to turn that intuition into a practical monitoring tool."
        ),
        "projects_defi_story_title": "Why the DeFi Analyzer",
        "projects_defi_story_body": (
            "I built this analyzer to turn raw CSV exports into practical finance insights: "
            "revenue, sustainability, valuation, and scenarios.\n\n"
            "The goal is simple: move quickly from data to a clear decision."
        ),
        "projects_coming_soon": "Next module in preparation.",
        "projects_open_rvvix": "Open RVVIX",
        "projects_open_funding": "Open Funding Monitor",
        "projects_open_defi": "Open DeFi Analyzer",
        "projects_tools": "Tools",
        "projects_tool_overview": "Tool overview",
        "projects_defi_tags": ["defi", "valuation", "sustainability", "scenarios"],
        "projects_funding_tags": ["funding", "basis", "futures", "crowding"],
        "defi_problem": "Protocol financial analysis from manual DeFi CSV files.",
        "defi_outputs": "Outputs: monthly KPIs, scenarios, memo PDF.",
        "funding_problem": "Quick read of crowded long/short regimes from Binance futures funding and basis.",
        "funding_outputs": "Outputs: funding_monitor.xlsx and funding_alerts.txt",
        "about_title": "About me",
        "about_subtitle": "Execution + data + finance to deliver decision-ready outputs.",
        "about_pitch": (
            "Actively looking for a corporate finance role: FP&A, cost control, "
            "revenue/margin steering, and driver-based performance models."
        ),
        "about_summary_title": "Professional Summary",
        "about_summary_b1": "Execution-focused finance profile with strong modeling and automation capability.",
        "about_summary_b2": "Builds KPI frameworks and processes for fast, reliable decision-making.",
        "about_summary_b3": "Data-driven analysis across variance, cash-flow, margin, and cost control.",
        "about_summary_b4": "Delivers robust reporting tools for cross-functional teams.",
        "about_summary_b5": "Comfortable in international and remote collaboration environments.",
        "about_experience": "Experience",
        "about_exp1_title": "Management Controller - Securitas",
        "about_exp1_meta": "Lyon | 2025-10-24 to 2027-06-30 (ongoing)",
        "about_exp1_b1": "Multi-entity and multi-product control of margin, revenue, and cost performance.",
        "about_exp1_b2": "Budget vs actual variance analysis with actionable recommendations.",
        "about_exp1_b3": "Improved revenue acceleration initiatives and margin quality.",
        "about_exp1_b4": "Eliminated/normalized intra-group margin effects for cleaner management views.",
        "about_exp1_b5": "Automated reporting workflows and improved finance processes.",
        "about_exp2_title": "Internship - Banque de Savoie",
        "about_exp2_meta": "Lyon | 2024-03 to 2024-08",
        "about_exp2_b1": "Handled KYC obligations and documentation compliance updates.",
        "about_exp2_b2": "Maintained client documentation quality and regulatory consistency.",
        "about_exp2_b3": "Contributed to internal controls and process compliance routines.",
        "about_exp3_title": "Long-Term Experience - Australia",
        "about_exp3_meta": "Australia | 2024 - 2025",
        "about_exp3_b1": "6 months of farm work: discipline, autonomy, and consistent execution.",
        "about_exp3_b2": "Strengthened adaptability and professional English communication.",
        "about_skills": "Skills",
        "about_hard": "Skills / Tech stack",
        "skill_h1": "Excel, Power Query, Power BI, VBA",
        "skill_h2": "Python (pandas), Power Automate, workflow automation",
        "skill_h3": "Financial modeling, budgeting/forecasting, controlling, cash-flow, KPI steering",
        "about_education": "Education",
        "about_edu_1": "Master in Corporate Finance (in progress)",
        "about_edu_2": "Bachelor in Finance / Management",
        "about_target_title": "Target Role",
        "about_target_1": "Financial Planning & Analysis (FP&A)",
        "about_target_2": "Cost, margin, and revenue performance control",
        "about_target_3": "Driver-based planning and performance modeling",
        "about_links": "Links",
        "link_github": "GitHub (placeholder)",
        "link_linkedin": "LinkedIn (placeholder)",
        "about_contact_title": "Contact",
        "about_email": "Email: lemonnierevan1@gmail.com",
        "about_phone": "Phone: 0771160637",
        "photo_title": "Profile photo",
        "photo_uploader": "Upload a photo",
        "photo_help": "PNG/JPG, used for CV presentation.",
        "photo_placeholder": "Add a photo to personalize the CV page.",
        "rvvix_title": "RV vs VIX (VRP) - Desk Dashboard",
        "rvvix_caption": "Realized Vol 20d (RV20), VIX, VRP proxy, regimes and signals.",
        "refreshing": "Refreshing data...",
        "updated_at": "Data updated at",
        "latest_date": "Latest date",
        "no_data": "No data on selected period.",
        "range_label": "Range",
        "range_3m": "3M",
        "range_1y": "1Y",
        "range_all": "All",
        "snapshot_title": "Today snapshot",
        "charts_title": "Charts",
        "tables_title": "Tables",
        "recent_signals": "Recent non-neutral signals (last 30)",
        "extremes_title": "Extremes",
        "today_marker": "Today",
        "label_vix": "VIX",
        "label_rv20": "RV20",
        "label_vrp": "VRP",
        "col_date": "Date",
        "col_vix": "VIX",
        "col_rv20": "RV20",
        "col_vrp": "VRP",
        "col_regime": "Regime",
        "col_signal": "Signal",
        "percentile": "Pct",
        "regime": "Regime",
        "signal": "Signal",
        "vix_vs_rv20": "VIX vs RV20",
        "vol_pct": "Vol (%)",
        "series": "Series",
        "vrp_p10": "VRP P10",
        "vrp_p90": "VRP P90",
        "vrp_with_lines": "VRP with P10/P90 thresholds",
        "vol_points": "Vol points",
        "top10_expensive": "Top 10 expensive protection",
        "top10_cheap": "Top 10 cheap protection",
        "download_csv": "Download CSV",
        "regime_stress": "stress",
        "regime_normal": "normal",
        "signal_cheap": "cheap protection",
        "signal_expensive": "expensive protection",
        "signal_neutral": "neutral",
        "so_what_title": "Interpretation",
        "so_what_stress_signal": "Stress + extreme signal: reduce risk quickly.",
        "so_what_stress": "Stress regime: reinforce hedging.",
        "so_what_cheap": "Protection looks cheap: hedge opportunity.",
        "so_what_expensive": "Protection looks expensive: optimize hedge spend.",
        "so_what_normal": "Normal regime and neutral signal: stable posture.",
        "rvvix_guide_title": "Quick guide",
        "rvvix_guide_body": (
            "What it does: tracks implied vs realized volatility premium to prioritize hedging and risk posture.\n\n"
            "How to use: choose a range, read Today snapshot, then review VRP and non-neutral signals.\n\n"
            "How to read: high VRP = expensive protection, low VRP = relatively cheaper protection."
        ),
        "funding_title": "Funding & Basis Crowd Monitor",
        "funding_caption": "Desk monitoring for crowded long/short regimes on Binance futures.",
        "funding_tags": ["funding", "basis", "crowding", "futures"],
        "funding_guide_title": "Quick guide",
        "funding_guide_body": (
            "Goal: detect crowding zones by combining funding rate and basis bps.\n\n"
            "Readout: high percentiles on funding+basis => crowded long, low percentiles => crowded short.\n\n"
            "Outputs: Excel monitor + text alerts file, overwritten each run."
        ),
        "funding_universe": "Universe",
        "funding_select_symbols": "Symbols",
        "funding_select_warning": "Select at least one symbol.",
        "funding_chart_symbol": "Symbol for charts",
        "funding_chart_funding": "Funding history with P10/P90 thresholds",
        "funding_chart_basis": "Basis history with P10/P90 thresholds",
        "funding_kpi_funding": "Funding",
        "funding_kpi_basis": "Basis",
        "col_symbol": "Symbol",
        "col_funding": "Funding",
        "col_basis": "Basis (bps)",
        "col_funding_pct": "Funding pct",
        "col_basis_pct": "Basis pct",
    },
}


def _inject_web3_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
        .stApp {
          background:
            radial-gradient(900px 450px at 90% -10%, rgba(91,140,255,0.24), transparent 60%),
            radial-gradient(700px 380px at -10% 10%, rgba(84,255,221,0.12), transparent 55%),
            linear-gradient(180deg, #060912 0%, #0A1020 100%);
        }
        [data-testid="stHeader"] { background: rgba(0,0,0,0); }
        .hero-title {
          margin: 0;
          line-height: 1.12;
          font-size: clamp(2rem, 3.6vw, 3rem);
          font-weight: 800;
          letter-spacing: -0.02em;
          background: linear-gradient(90deg, #dbeafe 0%, #7dd3fc 34%, #60a5fa 60%, #a78bfa 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          text-shadow: 0 0 28px rgba(96, 165, 250, 0.28);
        }
        .hero-subtitle { margin: 0.2rem 0 0; color: #b8c4e0; }
        [data-testid="stVerticalBlockBorderWrapper"] {
          background: linear-gradient(180deg, rgba(17,24,39,0.58), rgba(15,23,42,0.46));
          border: 1px solid rgba(148,163,184,0.22);
          backdrop-filter: blur(10px);
          border-radius: 14px;
          box-shadow: 0 8px 28px rgba(7, 10, 20, 0.4);
          transition: all 300ms ease;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
          border-color: rgba(96,165,250,0.48);
          box-shadow: 0 12px 34px rgba(37,99,235,0.26);
          transform: translateY(-1px);
        }
        .top-nav {
          position: sticky;
          top: 0.6rem;
          z-index: 100;
          backdrop-filter: blur(12px);
        }
        .stButton > button, .stDownloadButton > button {
          border: 0;
          border-radius: 12px;
          color: #f8fbff;
          font-weight: 700;
          transition: all 300ms ease;
          background: linear-gradient(120deg, #2563eb, #4f46e5 55%, #06b6d4);
          box-shadow: 0 10px 22px rgba(59,130,246,0.28);
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
          transform: translateY(-1px) scale(1.01);
          box-shadow: 0 14px 28px rgba(59,130,246,0.40);
        }
        div[role="radiogroup"] {
          gap: 0.45rem;
          flex-wrap: wrap;
        }
        div[role="radiogroup"] > label {
          background: rgba(148,163,184,0.14);
          border: 1px solid rgba(148,163,184,0.28);
          padding: 0.36rem 0.9rem;
          border-radius: 999px;
          transition: all 300ms ease;
        }
        div[role="radiogroup"] > label:has(input:checked) {
          background: linear-gradient(130deg, rgba(37,99,235,0.62), rgba(79,70,229,0.55));
          border-color: rgba(96,165,250,0.95);
          box-shadow: 0 10px 24px rgba(37,99,235,0.28);
        }
        [data-testid="stMetric"] {
          background: rgba(10,16,32,0.62);
          border: 1px solid rgba(96,165,250,0.24);
          border-radius: 12px;
          box-shadow: 0 8px 22px rgba(2,8,23,0.5);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_home(t: dict) -> None:
    page_header(t["home_title"], t["home_subtitle"])
    hero = st.container(border=True)
    hero.caption(t["home_subtitle_2"])
    left, right = hero.columns(2)
    if left.button(t["home_open_rvvix"], width="stretch"):
        _open_tool("rvvix")
    if right.button(t["home_view_projects"], width="stretch"):
        st.session_state["page"] = "projects"
        st.rerun()

    tools = section(t["latest_tools"])
    with tools:
        card(
            title=t["nav_rvvix"],
            body=f"{t['rvvix_problem']}\n\n{t['rvvix_outputs']}",
            tags=t["rvvix_tags"],
            cta_label=t["home_open_rvvix"],
            cta_action=lambda: _open_tool("rvvix"),
            cta_key="home_card_open_rvvix",
        )


def render_projects(t: dict) -> None:
    page_header(t["projects_title"], t["projects_subtitle"])
    intro = section(t["projects_intro_title"])
    with intro:
        st.write(t["projects_intro_body"])

    rvvix_box = section(t["nav_rvvix"])
    with rvvix_box:
        left, right = st.columns([4, 1], gap="medium")
        with left:
            st.caption(t["projects_tool_overview"])
            st.write(t["rvvix_problem"])
            st.write(t["rvvix_outputs"])
            st.caption(t["projects_rvvix_story_title"])
            st.write(t["projects_rvvix_story_body"])
            st.caption(" | ".join(t["rvvix_tags"]))
        with right:
            if st.button(t["projects_open_rvvix"], key="projects_box_open_rvvix", width="stretch"):
                _open_tool("rvvix")

    funding_box = section(t["nav_funding"])
    with funding_box:
        left, right = st.columns([4, 1], gap="medium")
        with left:
            st.caption(t["projects_tool_overview"])
            st.write(t["funding_problem"])
            st.write(t["funding_outputs"])
            funding_tags = t.get("projects_funding_tags", ["funding", "basis", "futures", "crowding"])
            st.caption(" | ".join(funding_tags))
        with right:
            if st.button(t["projects_open_funding"], key="projects_box_open_funding", width="stretch"):
                _open_tool("funding")

    defi_box = section(t["nav_defi"])
    with defi_box:
        left, right = st.columns([4, 1], gap="medium")
        with left:
            st.caption(t["projects_tool_overview"])
            st.write(t["defi_problem"])
            st.write(t["defi_outputs"])
            st.caption(t["projects_defi_story_title"])
            st.write(t["projects_defi_story_body"])
            defi_tags = t.get("projects_defi_tags", ["defi", "valuation", "sustainability", "scenario"])
            st.caption(" | ".join(defi_tags))
        with right:
            if st.button(t["projects_open_defi"], key="projects_box_open_defi", width="stretch"):
                _open_tool("defi")

    upcoming = section(t["projects_coming_soon"])
    with upcoming:
        st.caption(t["projects_coming_soon"])


def render_about(t: dict) -> None:
    page_header(t["about_title"], t["about_subtitle"])
    intro = st.container(border=True)
    with intro:
        st.write(t["about_pitch"])

    left, right = st.columns([1.6, 1], gap="large")

    with left:
        about = section(t["about_summary_title"])
        with about:
            st.write(f"- {t['about_summary_b1']}")
            st.write(f"- {t['about_summary_b2']}")
            st.write(f"- {t['about_summary_b3']}")
            st.write(f"- {t['about_summary_b4']}")
            st.write(f"- {t['about_summary_b5']}")
        experience = section(t["about_experience"])
        with experience:
            st.write(f"**{t['about_exp1_title']}**")
            st.caption(t["about_exp1_meta"])
            st.write(f"- {t['about_exp1_b1']}")
            st.write(f"- {t['about_exp1_b2']}")
            st.write(f"- {t['about_exp1_b3']}")
            st.write(f"- {t['about_exp1_b4']}")
            st.write(f"- {t['about_exp1_b5']}")
            st.write(f"**{t['about_exp2_title']}**")
            st.caption(t["about_exp2_meta"])
            st.write(f"- {t['about_exp2_b1']}")
            st.write(f"- {t['about_exp2_b2']}")
            st.write(f"- {t['about_exp2_b3']}")
            st.write(f"**{t['about_exp3_title']}**")
            st.caption(t["about_exp3_meta"])
            st.write(f"- {t['about_exp3_b1']}")
            st.write(f"- {t['about_exp3_b2']}")

    with right:
        target = section(t["about_target_title"])
        with target:
            st.write(f"- {t['about_target_1']}")
            st.write(f"- {t['about_target_2']}")
            st.write(f"- {t['about_target_3']}")
        skills = section(t["about_skills"])
        with skills:
            st.write(f"**{t['about_hard']}**")
            st.write(f"- {t['skill_h1']}")
            st.write(f"- {t['skill_h2']}")
            st.write(f"- {t['skill_h3']}")
        education = section(t["about_education"])
        with education:
            st.write(f"- {t['about_edu_1']}")
            st.write(f"- {t['about_edu_2']}")
        contact = section(t["about_contact_title"])
        with contact:
            st.write(f"- {t['about_email']}")
            st.write(f"- {t['about_phone']}")
        links = section(t["about_links"])
        with links:
            st.write(f"- {t['link_github']}")
            st.write(f"- {t['link_linkedin']}")


def _open_page(page: str) -> None:
    st.session_state["active_tool"] = None
    st.session_state["page"] = page
    st.rerun()


def _open_tool(tool: str) -> None:
    st.session_state["active_tool"] = tool
    st.session_state["page"] = tool
    st.rerun()


def main() -> None:
    default_lang = st.session_state.get("lang", "fr")
    st.set_page_config(
        page_title=STRINGS[default_lang]["page_title"],
        page_icon=":bar_chart:",
        layout="wide",
    )

    if "lang" not in st.session_state:
        st.session_state["lang"] = "fr"
    if "page" not in st.session_state:
        st.session_state["page"] = "home"
    if "active_tool" not in st.session_state:
        st.session_state["active_tool"] = None

    _inject_web3_styles()

    current_lang = st.session_state["lang"]
    t = STRINGS[current_lang]
    pages = ["home", "projects", "about"]
    tool_pages = {"rvvix", "defi", "funding"}
    labels = {
        "home": t["nav_home"],
        "projects": t["nav_projects"],
        "about": t["nav_about"],
    }
    active_page = st.session_state["page"]
    current_page = active_page if active_page in pages else "projects"

    st.markdown('<div class="top-nav">', unsafe_allow_html=True)
    topbar = st.container(border=True)
    left, right = topbar.columns([5, 1], gap="medium")
    with left:
        page = st.radio(
            label=t["nav_label"],
            options=pages,
            index=pages.index(current_page),
            format_func=lambda key: labels[key],
            horizontal=True,
            label_visibility="collapsed",
            key="top_nav",
        )
    with right:
        lang = st.selectbox(
            label=t["lang_label"],
            options=["fr", "en"],
            index=0 if current_lang == "fr" else 1,
            format_func=str.upper,
            key="top_lang",
        )
    st.markdown("</div>", unsafe_allow_html=True)

    if lang != current_lang:
        st.session_state["lang"] = lang
        st.rerun()

    if active_page in tool_pages:
        if page != "projects":
            _open_page(page)
    else:
        st.session_state["page"] = page
    t = STRINGS[st.session_state["lang"]]

    current = st.session_state["page"]

    if current in {"rvvix", "funding"}:
        if st.button(t["refresh"], width="content"):
            st.cache_data.clear()
            st.rerun()

    if current == "home":
        render_home(t)
    elif current == "projects":
        render_projects(t)
    elif current == "rvvix":
        if st.button(t["tool_back_projects"], width="content"):
            _open_page("projects")
        render_rvvix(t)
    elif current == "defi":
        if st.button(t["tool_back_projects"], width="content"):
            _open_page("projects")
        render_defi_analyzer_page()
    elif current == "funding":
        if st.button(t["tool_back_projects"], width="content"):
            _open_page("projects")
        render_funding_monitor(t)
    elif current == "about":
        render_about(t)


if __name__ == "__main__":
    main()

