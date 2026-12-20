"""
Gravel Coach V2 — Sidebar navigation.

Renders the permanent sidebar with:
  - Logo
  - Main navigation (6 pages)
  - Divider
  - Quick sync status
  - Version info
"""
from __future__ import annotations

import streamlit as st
from components.state import get_page, navigate_to


# ── Navigation definition ──
NAV_SECTIONS = [
    {"key": "dashboard",    "icon": ":material/home:",          "label": "Tableau de bord"},
    {"key": "activities",   "icon": ":material/directions_bike:", "label": "Activités"},
    {"key": "performance",  "icon": ":material/show_chart:",      "label": "Performance"},
    {"key": "coach",        "icon": ":material/psychology:",      "label": "Coach IA"},
    {"key": "goals",        "icon": ":material/flag:",            "label": "Objectifs"},
    {"key": "maintenance",  "icon": ":material/build:",           "label": "Entretien"},
    {"key": "connections",  "icon": ":material/sync:",            "label": "Connexions"},
    {"key": "settings",     "icon": ":material/settings:",        "label": "Paramètres"},
]


def render_sidebar():
    """Render the complete sidebar navigation."""
    with st.sidebar:
        # ── Profil ──
        import connections as cx
        from components.state import load_data
        name = st.session_state.get("rider_name", "Paul")
        last = cx.last_garmin_sync(load_data())
        dot = "gc-dot" if last else "gc-dot off"
        status = f"Garmin · {cx.time_ago(last)}" if last else "Garmin non synchronisé"
        st.markdown(f"""
        <div class="gc-profile">
            <div class="gc-avatar">{(name[:1] or 'G').upper()}</div>
            <div><div class="gc-profile-name">{name}</div>
                 <div class="gc-profile-sub">Gravel Coach</div></div>
        </div>
        <div class="gc-syncchip"><span class="{dot}"></span>{status}</div>
        """, unsafe_allow_html=True)

        # ── Build navigation items ──
        # We use radio for clean URL-free navigation
        nav_labels = []
        nav_keys = []
        separator_after = 4  # After "Objectifs"

        for item in NAV_SECTIONS:
            nav_labels.append(f"{item['icon']} {item['label']}")
            nav_keys.append(item["key"])

        # Determine current index
        current_page = get_page()
        current_idx = 0
        for i, key in enumerate(nav_keys):
            if key == current_page:
                current_idx = i
                break

        # Insert separator before Settings via CSS-styled radio
        selected = st.radio(
            "Navigation",
            nav_labels,
            index=current_idx,
            label_visibility="collapsed",
            key="nav_radio",
        )

        # Update page from selection
        selected_idx = nav_labels.index(selected) if selected in nav_labels else 0
        new_page = nav_keys[selected_idx]
        if new_page != current_page:
            navigate_to(new_page)
            st.rerun()

    return new_page
