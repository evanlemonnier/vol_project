from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

root = Path(__file__).resolve().parents[1]
src_path = root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from defi.ui import render_defi_analyzer_page  # noqa: E402


st.set_page_config(page_title="DeFi Analyzer", page_icon=":money_with_wings:", layout="wide")
render_defi_analyzer_page()
