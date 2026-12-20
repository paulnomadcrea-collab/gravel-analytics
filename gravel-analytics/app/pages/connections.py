"""
Gravel Coach V2 — Connexions.

Un seul endroit pour alimenter l'app : Garmin Connect (synchro en un clic),
import de fichiers (glisser-déposer) et état des autres services.
"""
from __future__ import annotations

import streamlit as st

import connections as cx
from components.state import clear_data_cache
from components.ui import page_header, section_title


def _badge(kind: str, text: str) -> str:
    return f'<span class="gc-badge {kind}">{text}</span>'


def _conn_card(initial: str, name: str, sub: str, badge: str) -> None:
    st.markdown(
        f'<div class="gc-card"><div class="gc-conn"><div class="gc-conn-ic">{initial}</div>'
        f'<div><div class="gc-conn-name">{name}</div><div class="gc-conn-sub">{sub}</div></div>{badge}</div></div>',
        unsafe_allow_html=True,
    )


def render(df):
    page_header("CONNEXIONS", "Tes sources de données",
                "Garmin se synchronise en un clic, les fichiers se déposent directement")

    last = cx.last_garmin_sync(df)
    configured = cx.credentials_configured() or bool(st.session_state.get("garmin_email"))
    days = st.session_state.get("garmin_days_custom", cx.smart_days(df))

    # ── Garmin Connect ──
    pending = st.session_state.get("garmin_mfa")
    if pending:
        badge = _badge("warn", "Code requis")
    elif last is None:
        badge = _badge("off", "Pas encore synchronisé")
    else:
        badge = _badge("ok", "Connecté")
    sub = f"Dernière sortie reçue {cx.time_ago(last)}" if last else "Aucune sortie reçue pour l'instant"
    _conn_card("G", "Garmin Connect", sub, badge)

    # Étape MFA : un seul champ + un bouton, sans quitter la page
    if pending:
        with st.form("garmin_mfa_form", clear_on_submit=True):
            st.markdown("Garmin t'a envoyé un code de vérification par SMS ou email.")
            code = st.text_input("Code de vérification", max_chars=8, key="garmin_mfa_code")
            if st.form_submit_button("Valider et synchroniser", type="primary"):
                if not code.strip():
                    st.warning("Saisis le code reçu.")
                else:
                    try:
                        with st.spinner("Validation et récupération des sorties…"):
                            n = cx.finish_garmin_sync_mfa(pending["client"], pending["state"], code, pending["days"])
                        st.session_state.pop("garmin_mfa", None)
                        clear_data_cache()
                        st.success(f"{n} sortie(s) synchronisée(s).")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"{ex}")
        if st.button("Annuler", key="garmin_mfa_cancel"):
            st.session_state.pop("garmin_mfa", None)
            st.rerun()
    else:
        email = password = None
        if not configured:
            with st.form("garmin_login_form"):
                st.markdown("Connecte-toi une fois : l'email et le mot de passe restent uniquement dans cette session.")
                c1, c2 = st.columns(2)
                email = c1.text_input("Email Garmin", key="settings_garmin_email")
                password = c2.text_input("Mot de passe Garmin", type="password", key="settings_garmin_pwd")
                go = st.form_submit_button("Se connecter et synchroniser", type="primary")
        else:
            go = st.button("Synchroniser maintenant", type="primary", key="garmin_sync_now")
            st.caption(f"Récupère les {days} derniers jours, soit depuis ta dernière sortie connue.")

        if go:
            if not configured and not (email and password):
                st.warning("Renseigne ton email et ton mot de passe Garmin.")
            else:
                try:
                    with st.spinner("Connexion à Garmin Connect et récupération des sorties…"):
                        status, payload = cx.start_garmin_sync(days, email, password)
                    if status == "needs_mfa":
                        client, state = payload
                        st.session_state["garmin_mfa"] = {"client": client, "state": state, "days": days}
                        if email:
                            st.session_state["garmin_email"] = email
                        st.rerun()
                    else:
                        if email:
                            st.session_state["garmin_email"] = email
                        clear_data_cache()
                        st.success(f"{payload} sortie(s) synchronisée(s).")
                        st.rerun()
                except Exception as ex:
                    st.error(f"{ex}")

        with st.expander("Options de synchro"):
            st.slider("Période à resynchroniser (jours)", 3, 365, days, key="garmin_days_custom",
                      help="Par défaut : depuis ta dernière sortie connue, plus 2 jours de marge.")

    # ── Import de fichiers ──
    section_title("📥", "Importer des fichiers")
    st.caption("Dépose plusieurs fichiers FIT, GPX ou TCX d'un coup. Les doublons sont ignorés.")
    files = st.file_uploader("Glisse tes fichiers ici", type=list(cx.SUPPORTED),
                             accept_multiple_files=True, key="connections_files", label_visibility="collapsed")
    if files:
        if st.button(f"Importer {len(files)} fichier(s)", type="primary", key="connections_import"):
            ok = 0
            bar = st.progress(0.0)
            for i, f in enumerate(files, 1):
                status, msg = cx.import_file(f.name, f.getvalue())
                ok += status == "ok"
                (st.success if status == "ok" else st.info if status == "duplicate" else st.error)(msg)
                bar.progress(i / len(files))
            if ok:
                clear_data_cache()
                st.toast(f"{ok} sortie(s) ajoutée(s)")

    # ── Autres services ──
    section_title("🔗", "Autres services")
    _conn_card("Z", "Zwift", "Remonte automatiquement par Garmin Connect, rien à configurer", _badge("ok", "Via Garmin"))
    _conn_card("S", "Strava", "Indisponible : l'API Strava est devenue payante", _badge("off", "Indisponible"))
