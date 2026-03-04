from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence

import streamlit as st


def page_header(title: str, subtitle: str | None = None, badge: str | None = None) -> None:
    """Render a page hero with safe native Streamlit primitives."""
    box = st.container(border=True)
    with box:
        st.caption(badge or "PORTFOLIO")
        st.title(title)
        if subtitle:
            st.caption(subtitle)


def section(title: str):
    """Render a titled section container."""
    box = st.container(border=True)
    with box:
        st.subheader(title)
    return box


def _render_tags(tags: Iterable[str] | None) -> None:
    if not tags:
        return
    st.caption(" | ".join(tags))


def card(
    title: str,
    body: str,
    tags: Iterable[str] | None = None,
    cta_label: str | None = None,
    cta_action: Callable[[], None] | None = None,
    cta_key: str | None = None,
) -> None:
    """Render a simple content card with optional CTA."""
    left, right = st.columns([4, 1])
    with left:
        st.markdown(f"**{title}**")
        st.write(body)
        _render_tags(tags)
    with right:
        if cta_label and cta_action:
            if st.button(cta_label, width="stretch", key=cta_key):
                cta_action()


def kpi_cards(items: Sequence[tuple[str, str, str | None]]) -> None:
    if not items:
        return
    cols = st.columns(len(items))
    for col, (label, value, extra) in zip(cols, items):
        with col:
            st.metric(label=label, value=value, delta=extra if extra else None)
