"""
Stockage des activités synchronisées (SQLite local ou Turso cloud).

Turso (cloud SQLite) est utilisé quand TURSO_DB_URL et TURSO_AUTH_TOKEN
sont définis dans les secrets Streamlit ou les variables d'environnement.
Sinon, on retombe sur SQLite local (dev).

Mode embedded replica : fichier local comme cache + sync vers Turso cloud.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Iterable

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "gravel.db"

# ─────────────── Connection factory ───────────────

_USE_TURSO: bool | None = None  # cached after first check


def _turso_credentials() -> tuple[str, str] | None:
    """Return (url, token) from Streamlit secrets or env vars, or None."""
    # Try Streamlit secrets first
    try:
        import streamlit as st
        url = st.secrets.get("TURSO_DB_URL", "")
        token = st.secrets.get("TURSO_AUTH_TOKEN", "")
        if url and token:
            return (url, token)
    except Exception:
        pass
    # Fallback to env vars
    url = os.environ.get("TURSO_DB_URL", "")
    token = os.environ.get("TURSO_AUTH_TOKEN", "")
    if url and token:
        return (url, token)
    return None


def _is_turso() -> bool:
    """Check (once) whether Turso credentials are available."""
    global _USE_TURSO
    if _USE_TURSO is None:
        creds = _turso_credentials()
        if creds is None:
            _USE_TURSO = False
        else:
            try:
                import libsql_experimental  # noqa: F401
                _USE_TURSO = True
            except ImportError:
                _USE_TURSO = False
    return _USE_TURSO


def get_conn():
    """Open a DB connection — Turso embedded replica if configured, else local SQLite."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if _is_turso():
        import libsql_experimental as libsql
        creds = _turso_credentials()
        url, token = creds
        conn = libsql.connect(
            str(DB_PATH),
            sync_url=url,
            auth_token=token,
        )
        conn.sync()
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row

    # ── Schema creation ──
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS activities (
            activity_id INTEGER PRIMARY KEY,
            source TEXT DEFAULT 'garmin',
            category TEXT DEFAULT 'outdoor',
            start_time TEXT,
            name TEXT,
            activity_type TEXT,
            distance_m REAL,
            duration_s REAL,
            elevation_gain_m REAL,
            avg_speed_kmh REAL,
            max_speed_kmh REAL,
            avg_power_w REAL,
            max_power_w REAL,
            normalized_power_w REAL,
            avg_hr INTEGER,
            max_hr INTEGER,
            calories REAL,
            training_load REAL,
            tss REAL,
            avg_z2_power_w REAL,
            watts_per_kg REAL,
            raw_json TEXT
        )
        """
    )
    # Migrations : ajouter les colonnes manquantes
    cursor = conn.execute("PRAGMA table_info(activities)")
    columns = {row[1] for row in cursor}
    if "source" not in columns:
        conn.execute("ALTER TABLE activities ADD COLUMN source TEXT DEFAULT 'garmin'")
    if "category" not in columns:
        conn.execute("ALTER TABLE activities ADD COLUMN category TEXT DEFAULT 'outdoor'")
    if "watts_per_kg" not in columns:
        conn.execute("ALTER TABLE activities ADD COLUMN watts_per_kg REAL")
    # Phase 1 — colonnes d'analyse détaillée
    for col_name in (
        "cadence_avg", "cadence_max",
        "best_5s_w", "best_1m_w", "best_5m_w", "best_20m_w", "best_60m_w",
        "difficulty_score", "intensity_factor",
    ):
        if col_name not in columns:
            conn.execute(f"ALTER TABLE activities ADD COLUMN {col_name} REAL")
    conn.commit()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS power_curve (
            activity_id INTEGER,
            duration_s INTEGER,
            power_w REAL,
            PRIMARY KEY (activity_id, duration_s)
        )
        """
    )
    # Phase 1 — historique FTP
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ftp_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            ftp_w REAL NOT NULL,
            source TEXT DEFAULT 'manual',
            notes TEXT
        )
        """
    )
    # Phase 1 — fichiers importés
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ride_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_id INTEGER,
            filename TEXT NOT NULL,
            file_format TEXT,
            imported_at TEXT,
            file_hash TEXT,
            FOREIGN KEY (activity_id) REFERENCES activities(activity_id)
        )
        """
    )
    # Entretien vélo — pièces d'usure suivies
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS maintenance_parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grp TEXT NOT NULL DEFAULT 'bike',
            name TEXT NOT NULL,
            icon TEXT DEFAULT 'wrench',
            kind TEXT NOT NULL,
            interval REAL NOT NULL,
            label TEXT DEFAULT 'Contrôle',
            meta TEXT DEFAULT '',
            since TEXT NOT NULL,
            include_indoor INTEGER DEFAULT 1
        )
        """
    )
    conn.commit()

    # Sync schema to cloud after creation
    if _is_turso():
        conn.sync()

    return conn


def _sync_if_turso(conn) -> None:
    """Sync to Turso cloud after writes, if using Turso."""
    if _is_turso():
        try:
            conn.sync()
        except Exception:
            pass


# ─────────────── Pandas helper ───────────────

def _read_sql(query: str, conn) -> "pd.DataFrame":
    """Read SQL into a DataFrame, compatible with both sqlite3 and libsql connections."""
    import pandas as pd
    try:
        # Works with sqlite3 connections
        return pd.read_sql_query(query, conn)
    except Exception:
        # Fallback for libsql: execute + build DataFrame manually
        cursor = conn.execute(query)
        rows = cursor.fetchall()
        if not rows:
            # Get column names from description
            col_names = [desc[0] for desc in cursor.description] if cursor.description else []
            return pd.DataFrame(columns=col_names)
        col_names = [desc[0] for desc in cursor.description]
        return pd.DataFrame(rows, columns=col_names)


# ─────────────── Activity helpers ───────────────

INDOOR_ACTIVITY_TYPES = {
    "virtual_ride", "indoor_cycling", "indoor_biking",
    "virtual_ride_zwift", "cycling_virtual", "stationary_cycling",
}

ZWIFT_KEYWORDS = {"zwift", "watopia", "innsbruck", "richmond", "london",
                  "new york", "paris", "makuri", "france", "scotland", "yorkshire"}


def detect_category(a: dict) -> str:
    """Détecte la catégorie d'une activité : 'indoor_zwift', 'indoor', ou 'outdoor'.

    Logique :
    1. Le type d'activité Garmin contient virtual/indoor → indoor
    2. Le nom de l'activité contient des mots-clés Zwift → indoor_zwift
    3. Distance nulle/très faible + puissance → indoor (home trainer)
    4. Sinon → outdoor
    """
    activity_type = (a.get("activity_type") or "").lower()
    name = (a.get("name") or "").lower()

    # Vérifier le type d'activité
    is_indoor_type = any(t in activity_type for t in ("virtual", "indoor", "stationary"))

    # Vérifier les mots-clés Zwift dans le nom
    is_zwift = any(kw in name for kw in ZWIFT_KEYWORDS)

    # Vérifier aussi dans le raw_json si dispo
    raw = a.get("raw_json") or ""
    if isinstance(raw, str):
        raw_lower = raw.lower()
        if not is_zwift:
            is_zwift = any(kw in raw_lower for kw in ("zwift", "virtualride"))

    if is_zwift or (is_indoor_type and "zwift" in name):
        return "indoor_zwift"
    elif is_indoor_type:
        return "indoor"
    elif a.get("distance_m") is not None and a["distance_m"] == 0 and a.get("avg_power_w"):
        return "indoor"
    else:
        return "outdoor"


_ACTIVITY_COLUMNS = [
    "activity_id", "source", "category", "start_time", "name", "activity_type",
    "distance_m", "duration_s", "elevation_gain_m", "avg_speed_kmh", "max_speed_kmh",
    "avg_power_w", "max_power_w", "normalized_power_w", "avg_hr", "max_hr",
    "calories", "training_load", "tss", "avg_z2_power_w", "watts_per_kg",
    "cadence_avg", "cadence_max",
    "best_5s_w", "best_1m_w", "best_5m_w", "best_20m_w", "best_60m_w",
    "difficulty_score", "intensity_factor",
    "raw_json",
]


def upsert_activity(conn, a: dict) -> None:
    # S'assurer que source et category sont toujours présents
    if "source" not in a:
        a["source"] = "garmin"
    if "category" not in a:
        a["category"] = detect_category(a)
    # Remplir les colonnes manquantes avec None
    for col in _ACTIVITY_COLUMNS:
        if col not in a:
            a[col] = None

    cols_str = ", ".join(_ACTIVITY_COLUMNS)
    vals_str = ", ".join(f":{c}" for c in _ACTIVITY_COLUMNS)
    update_str = ", ".join(f"{c}=excluded.{c}" for c in _ACTIVITY_COLUMNS if c != "activity_id")

    conn.execute(
        f"""
        INSERT INTO activities ({cols_str})
        VALUES ({vals_str})
        ON CONFLICT(activity_id) DO UPDATE SET {update_str}
        """,
        a,
    )
    conn.commit()
    _sync_if_turso(conn)


def upsert_power_curve(conn, activity_id: int, curve: dict[int, float]) -> None:
    rows = [(activity_id, dur, watts) for dur, watts in curve.items()]
    conn.executemany(
        "INSERT OR REPLACE INTO power_curve (activity_id, duration_s, power_w) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()
    _sync_if_turso(conn)


def known_activity_ids(conn) -> set[int]:
    return {row[0] for row in conn.execute("SELECT activity_id FROM activities")}


def load_activities_df():
    import pandas as pd

    conn = get_conn()
    df = _read_sql("SELECT * FROM activities ORDER BY start_time", conn)
    conn.close()
    if not df.empty:
        df["start_time"] = pd.to_datetime(df["start_time"])
    return df


def load_best_power_curve():
    """Meilleure puissance jamais tenue pour chaque durée, tous rides confondus."""
    import pandas as pd

    conn = get_conn()
    df = _read_sql(
        "SELECT duration_s, MAX(power_w) as power_w FROM power_curve GROUP BY duration_s ORDER BY duration_s",
        conn,
    )
    conn.close()
    return df


# ─────────────── Phase 1 — ride_files helpers ───────────────

def save_ride_file(conn, activity_id: int, filename: str,
                   file_format: str, file_hash: str) -> None:
    """Enregistre un fichier importé dans ride_files (évite les doublons par hash)."""
    import datetime as _dt
    existing = conn.execute(
        "SELECT id FROM ride_files WHERE file_hash = ?", (file_hash,)
    ).fetchone()
    if existing:
        return  # déjà importé
    conn.execute(
        """INSERT INTO ride_files (activity_id, filename, file_format, imported_at, file_hash)
           VALUES (?, ?, ?, ?, ?)""",
        (activity_id, filename, file_format, _dt.datetime.now().isoformat(), file_hash),
    )
    conn.commit()
    _sync_if_turso(conn)


def file_already_imported(conn, file_hash: str) -> bool:
    """Vérifie si un fichier a déjà été importé (par hash SHA-256)."""
    row = conn.execute("SELECT id FROM ride_files WHERE file_hash = ?", (file_hash,)).fetchone()
    return row is not None


# ─────────────── Phase 1 — ftp_history helpers ───────────────

def save_ftp(conn, date: str, ftp_w: float,
             source: str = "manual", notes: str = "") -> None:
    conn.execute(
        "INSERT INTO ftp_history (date, ftp_w, source, notes) VALUES (?, ?, ?, ?)",
        (date, ftp_w, source, notes),
    )
    conn.commit()
    _sync_if_turso(conn)


def load_ftp_history():
    import pandas as pd
    conn = get_conn()
    df = _read_sql("SELECT * FROM ftp_history ORDER BY date", conn)
    conn.close()
    return df


# ─────────────── Rider profile persistence ───────────────

def _ensure_profile_table(conn) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS rider_profile (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    conn.commit()


def save_rider_profile(conn, profile: dict) -> None:
    """Persist rider profile key/value pairs."""
    _ensure_profile_table(conn)
    for k, v in profile.items():
        conn.execute(
            "INSERT OR REPLACE INTO rider_profile (key, value) VALUES (?, ?)",
            (k, str(v)),
        )
    conn.commit()
    _sync_if_turso(conn)


def load_rider_profile(conn) -> dict:
    """Load rider profile. Returns {} if nothing saved yet."""
    _ensure_profile_table(conn)
    rows = conn.execute("SELECT key, value FROM rider_profile").fetchall()
    # Use tuple index access for libsql compatibility (no row_factory)
    return {row[0]: row[1] for row in rows}


def next_activity_id(conn) -> int:
    """Génère un ID unique pour une activité importée par fichier (négatif pour éviter les conflits Garmin/Strava)."""
    row = conn.execute("SELECT MIN(activity_id) FROM activities").fetchone()
    min_id = row[0] if row and row[0] is not None else 0
    return min(min_id, 0) - 1


# ─────────────── Entretien vélo — maintenance_parts helpers ───────────────

_MAINT_COLS = ["id", "grp", "name", "icon", "kind", "interval", "label", "meta", "since", "include_indoor"]


def _default_parts(now_iso: str) -> list[tuple]:
    """Pièces proposées au premier lancement (grp, name, icon, kind, interval, label, meta, include_indoor)."""
    return [
        ("quick", "Freins", "brake", "days", 90, "Contrôle plaquettes", "", 0),
        ("bike", "Chaîne", "chain", "km", 500, "Cirage", "", 1),
        ("bike", "Batteries de transmission", "battery", "h", 40, "charge", "", 1),
        ("bike", "Pneu avant", "tyre", "days", 180, "Contrôle préventif", "", 0),
        ("bike", "Pneu arrière", "tyre", "days", 180, "Contrôle préventif", "", 0),
    ]


def load_maintenance_parts(conn) -> list[dict]:
    """Liste des pièces suivies. Crée les pièces par défaut si la table est vide."""
    import datetime as _dt
    rows = conn.execute(f"SELECT {', '.join(_MAINT_COLS)} FROM maintenance_parts ORDER BY id").fetchall()
    if not rows:
        now = _dt.datetime.now().isoformat(timespec="seconds")
        for grp, name, icon, kind, interval, label, meta, inc in _default_parts(now):
            conn.execute(
                "INSERT INTO maintenance_parts (grp, name, icon, kind, interval, label, meta, since, include_indoor) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (grp, name, icon, kind, interval, label, meta, now, inc),
            )
        conn.commit()
        _sync_if_turso(conn)
        rows = conn.execute(f"SELECT {', '.join(_MAINT_COLS)} FROM maintenance_parts ORDER BY id").fetchall()
    return [dict(zip(_MAINT_COLS, tuple(r))) for r in rows]


def add_maintenance_part(conn, name: str, kind: str, interval: float, label: str,
                         since_iso: str, include_indoor: bool = True,
                         grp: str = "bike", icon: str = "wrench", meta: str = "") -> None:
    conn.execute(
        "INSERT INTO maintenance_parts (grp, name, icon, kind, interval, label, meta, since, include_indoor) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (grp, name, icon, kind, float(interval), label, meta, since_iso, 1 if include_indoor else 0),
    )
    conn.commit()
    _sync_if_turso(conn)


def update_maintenance_part(conn, part_id: int, interval: float, since_iso: str,
                            include_indoor: bool) -> None:
    conn.execute(
        "UPDATE maintenance_parts SET interval = ?, since = ?, include_indoor = ? WHERE id = ?",
        (float(interval), since_iso, 1 if include_indoor else 0, part_id),
    )
    conn.commit()
    _sync_if_turso(conn)


def mark_maintenance_done(conn, part_id: int, when_iso: str) -> None:
    conn.execute("UPDATE maintenance_parts SET since = ? WHERE id = ?", (when_iso, part_id))
    conn.commit()
    _sync_if_turso(conn)


def delete_maintenance_part(conn, part_id: int) -> None:
    conn.execute("DELETE FROM maintenance_parts WHERE id = ?", (part_id,))
    conn.commit()
    _sync_if_turso(conn)
