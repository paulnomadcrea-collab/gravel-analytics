"""
Gravel Coach V2 — Entretien vélo.

Suivi des pièces d'usure (chaîne, batteries, pneus, freins…) alimenté par les
sorties synchronisées depuis Garmin Connect.
"""
from __future__ import annotations

import datetime as dt
import html

import streamlit as st

import db
import maintenance as mt
from components.state import clear_data_cache
from components.ui import page_header, section_title, empty_state

KIND_LABELS = {"km": "Kilomètres", "h": "Heures de roulage", "days": "Jours"}
KIND_DEFAULT = {"km": 3000, "h": 40, "days": 180}

_CSS = """
<style>
.mt-row{padding:14px 0;border-bottom:1px solid var(--border)}
.mt-top{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.mt-name{font-family:'Archivo',sans-serif;font-weight:600;font-size:1rem;color:var(--text)}
.mt-sub{font-size:.8rem;color:var(--text-m);margin-top:2px}
.mt-rem{font-size:.8rem;color:var(--text-m);white-space:nowrap}
.mt-bar{height:5px;border-radius:5px;background:var(--muted);margin-top:10px;overflow:hidden}
.mt-bar i{display:block;height:100%;border-radius:5px;background:var(--primary)}
.mt-row.soon .mt-bar i{background:var(--yellow)}
.mt-row.late .mt-bar i{background:var(--red)}
.mt-row.late .mt-rem{color:var(--red);font-weight:600}
.mt-pill{display:inline-block;border-radius:999px;padding:3px 10px;font-size:.72rem;font-weight:600;background:rgba(196,90,90,.16);color:var(--red)}
.mt-pill.ok{background:var(--muted);color:var(--text-m)}
</style>
"""


def _row_html(part: dict, u: mt.Usage) -> str:
    cls = "late" if u.late else ("soon" if u.soon else "")
    name = html.escape(part["name"])
    sub = html.escape(mt.sub_text(part, u))
    rem = html.escape(mt.remaining_text(part, u))
    if part["grp"] == "quick":
        pill = (f'<span class="mt-pill">Dû il y a {mt.fmt_int(-u.remaining)} j</span>' if u.late
                else f'<span class="mt-pill ok">Dans {mt.fmt_int(u.remaining)} j</span>')
        return (f'<div class="mt-row {cls}"><div class="mt-top"><div><div class="mt-name">{name}</div>'
                f'<div class="mt-sub">{sub}</div></div>{pill}</div></div>')
    return (f'<div class="mt-row {cls}"><div class="mt-top"><div><div class="mt-name">{name}</div>'
            f'<div class="mt-sub">{sub}</div></div><div class="mt-rem">{rem}</div></div>'
            f'<div class="mt-bar"><i style="width:{u.pct * 100:.0f}%"></i></div></div>')


def _manage(conn, part: dict, u: mt.Usage) -> None:
    pid = part["id"]
    with st.expander(f"Gérer · {part['name']}"):
        c1, c2 = st.columns(2)
        interval = c1.number_input(
            f"Intervalle ({'km' if part['kind'] == 'km' else 'h' if part['kind'] == 'h' else 'jours'})",
            min_value=1.0, value=float(part["interval"]), step=1.0, key=f"mt_int_{pid}")
        since_dt = mt.parse_since(part["since"])
        since_date = c2.date_input("Dernier entretien", value=since_dt.date(), key=f"mt_since_{pid}")
        include_indoor = st.checkbox("Compter les sorties indoor / Zwift",
                                     value=bool(part["include_indoor"]), key=f"mt_in_{pid}",
                                     disabled=part["kind"] == "days")
        b1, b2, b3 = st.columns(3)
        if b1.button("Marquer comme fait", key=f"mt_done_{pid}", type="primary"):
            db.mark_maintenance_done(conn, pid, dt.datetime.now().isoformat(timespec="seconds"))
            st.rerun()
        if b2.button("Enregistrer", key=f"mt_save_{pid}"):
            new_since = since_dt if since_date == since_dt.date() else dt.datetime.combine(since_date, dt.time())
            db.update_maintenance_part(conn, pid, interval, new_since.isoformat(timespec="seconds"), include_indoor)
            st.rerun()
        if b3.button("Supprimer", key=f"mt_del_{pid}"):
            db.delete_maintenance_part(conn, pid)
            st.rerun()


def _add_form(conn) -> None:
    with st.expander("➕ Ajouter une pièce"):
        name = st.text_input("Nom", placeholder="Cassette, câbles, ruban de guidon", key="mt_new_name")
        c1, c2 = st.columns(2)
        kind = c1.selectbox("Mesure", list(KIND_LABELS), format_func=KIND_LABELS.get, key="mt_new_kind")
        interval = c2.number_input("Intervalle", min_value=1.0, value=float(KIND_DEFAULT[kind]),
                                   step=1.0, key=f"mt_new_int_{kind}")
        c3, c4 = st.columns(2)
        label = c3.text_input("Action d'entretien", value="Contrôle", key="mt_new_label")
        since = c4.date_input("Dernier entretien", value=dt.date.today(), key="mt_new_since")
        include_indoor = st.checkbox("Compter les sorties indoor / Zwift", value=True,
                                     key="mt_new_indoor", disabled=kind == "days")
        if st.button("Ajouter la pièce", type="primary", key="mt_new_add"):
            if not name.strip():
                st.warning("Donne un nom à la pièce.")
            else:
                db.add_maintenance_part(conn, name.strip(), kind, interval, label.strip() or "Contrôle",
                                        dt.datetime.combine(since, dt.time()).isoformat(timespec="seconds"),
                                        include_indoor)
                st.rerun()


def render(df):
    page_header("ENTRETIEN", "Entretien du vélo",
                "Usure calculée automatiquement à partir de tes sorties Garmin Connect")
    st.markdown(_CSS, unsafe_allow_html=True)

    conn = db.get_conn()
    try:
        parts = db.load_maintenance_parts(conn)

        if df is None or df.empty:
            st.info("Aucune sortie synchronisée pour l'instant : les compteurs km et heures restent à zéro "
                    "tant que Garmin Connect n'a pas été synchronisé (page Paramètres).")

        usage = {p["id"]: mt.compute_usage(p, df) for p in parts}
        quick = [p for p in parts if p["grp"] == "quick"]
        bike = [p for p in parts if p["grp"] == "bike"]

        late = [p for p in parts if usage[p["id"]].late]
        if late:
            st.warning("À faire : " + ", ".join(p["name"] for p in late))

        section_title("⚡", "Rapide")
        if quick:
            st.markdown("".join(_row_html(p, usage[p["id"]]) for p in quick), unsafe_allow_html=True)
            for p in quick:
                _manage(conn, p, usage[p["id"]])
        else:
            empty_state("🔧", "Rien ici", "Les contrôles ponctuels apparaissent dans cette section.")

        section_title("🚴", "Pièces du vélo")
        if bike:
            st.markdown("".join(_row_html(p, usage[p["id"]]) for p in bike), unsafe_allow_html=True)
            for p in bike:
                _manage(conn, p, usage[p["id"]])
        else:
            empty_state("🔧", "Aucune pièce suivie", "Ajoute ta première pièce ci-dessous.")

        _add_form(conn)
        st.caption("Les km et heures comptent les sorties démarrées après la date du dernier entretien. "
                   "Les pièces suivies en jours ne dépendent que du calendrier.")
    finally:
        conn.close()
