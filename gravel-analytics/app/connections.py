"""
Connexions — logique partagée (statut Garmin, synchro, import de fichiers).

Séparée de la page pour que la barre latérale et la page Connexions
affichent exactement le même état.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os

import pandas as pd

import db


# ───────────── Statut ─────────────

def last_garmin_sync(df: pd.DataFrame) -> dt.datetime | None:
    """Date de la dernière sortie Garmin connue (proxy de la dernière synchro)."""
    if df is None or df.empty or "source" not in df.columns:
        return None
    g = df[df["source"].fillna("garmin") == "garmin"]
    if g.empty:
        return None
    t = pd.to_datetime(g["start_time"])
    if t.dt.tz is not None:
        t = t.dt.tz_localize(None)
    return t.max().to_pydatetime()


def time_ago(when: dt.datetime | None, now: dt.datetime | None = None) -> str:
    if when is None:
        return "jamais"
    now = now or dt.datetime.now()
    s = max(0, int((now - when).total_seconds()))
    if s < 3600:
        return f"il y a {max(1, s // 60)} min"
    if s < 86400:
        return f"il y a {s // 3600} h"
    return f"il y a {s // 86400} j"


def smart_days(df: pd.DataFrame, margin: int = 2, lo: int = 3, hi: int = 365) -> int:
    """Nombre de jours à resynchroniser : depuis la dernière sortie connue + marge."""
    last = last_garmin_sync(df)
    if last is None:
        return 90
    days = (dt.datetime.now() - last).days + margin
    return max(lo, min(hi, days))


def credentials_configured() -> bool:
    """True si l'email/mot de passe Garmin viennent des secrets ou de l'environnement."""
    try:
        from garmin_sync import _get_credentials
        _get_credentials()
        return True
    except Exception:
        return False


# ───────────── Synchro Garmin ─────────────

def start_garmin_sync(days: int, email: str | None = None, password: str | None = None):
    """Connexion + synchro. Retourne ("done", n) ou ("needs_mfa", (client, state))."""
    from garmin_sync import login_step1
    from sync import sync_recent
    if email and password:
        os.environ["GARMIN_EMAIL"] = email
        os.environ["GARMIN_PASSWORD"] = password
    status, client, state = login_step1()
    if status == "needs_mfa":
        return "needs_mfa", (client, state)
    return "done", sync_recent(days_back=days, client=client)


def finish_garmin_sync_mfa(client, state, code: str, days: int) -> int:
    from garmin_sync import login_step2_mfa
    from sync import sync_recent
    client = login_step2_mfa(client, state, code.strip())
    return sync_recent(days_back=days, client=client)


# ───────────── Import de fichiers ─────────────

SUPPORTED = ("fit", "gpx", "tcx")


def import_file(name: str, raw: bytes) -> tuple[str, str]:
    """Importe un fichier. Retourne (statut, message) : statut ∈ ok | duplicate | error."""
    from file_import import parse_file, extract_summary_from_df
    ext = name.rsplit(".", 1)[-1].lower()
    if ext not in SUPPORTED:
        return "error", f"{name} : format non pris en charge (FIT, GPX ou TCX)."
    file_hash = hashlib.sha256(raw).hexdigest()
    conn = db.get_conn()
    try:
        if db.file_already_imported(conn, file_hash):
            return "duplicate", f"{name} : déjà importé."
        rec_df = parse_file(name, raw)
        summary = extract_summary_from_df(rec_df, name)
        activity_id = db.next_activity_id(conn)
        summary["activity_id"] = activity_id
        summary["source"] = "file"
        summary["raw_json"] = json.dumps({"filename": name})
        db.upsert_activity(conn, summary)
        db.save_ride_file(conn, activity_id, name, ext, file_hash)
        km = (summary.get("distance_m") or 0) / 1000
        return "ok", f"{name} : {km:.1f} km importés."
    except Exception as ex:  # un fichier cassé ne doit pas bloquer les autres
        return "error", f"{name} : {ex}"
    finally:
        conn.close()
