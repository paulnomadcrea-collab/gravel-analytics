"""
Entretien vélo — calcul de l'usure des pièces à partir des sorties synchronisées.

Pour chaque pièce, on additionne les km / heures des sorties démarrées après la
dernière date d'entretien (`since`). Les pièces suivies en jours ne dépendent
que du calendrier.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import pandas as pd


@dataclass
class Usage:
    used: float        # km, heures ou jours depuis le dernier entretien
    remaining: float   # négatif si dépassé
    pct: float         # 0..1 (plafonné)
    km: float          # km parcourus depuis le dernier entretien
    hours: float       # heures de roulage depuis le dernier entretien

    @property
    def late(self) -> bool:
        return self.remaining < 0

    @property
    def soon(self) -> bool:
        return self.pct >= 0.8


def parse_since(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(str(value)).replace(tzinfo=None)


def compute_usage(part: dict, df: pd.DataFrame, now: dt.datetime | None = None) -> Usage:
    now = now or dt.datetime.now()
    since = parse_since(part["since"])
    km = hours = 0.0
    if df is not None and not df.empty:
        starts = pd.to_datetime(df["start_time"])
        if starts.dt.tz is not None:
            starts = starts.dt.tz_localize(None)
        mask = starts > since
        if not part.get("include_indoor", 1) and "category" in df.columns:
            mask &= df["category"].fillna("outdoor") == "outdoor"
        sub = df[mask]
        km = float(sub["distance_m"].fillna(0).sum()) / 1000.0
        hours = float(sub["duration_s"].fillna(0).sum()) / 3600.0

    kind = part["kind"]
    if kind == "km":
        used = km
    elif kind == "h":
        used = hours
    else:
        used = float((now - since).days)
    interval = float(part["interval"]) or 1.0
    return Usage(used=used, remaining=interval - used,
                 pct=max(0.0, min(1.0, used / interval)), km=km, hours=hours)


def fmt_hours(h: float) -> str:
    total = max(0, round(h * 60))
    hh, mm = divmod(total, 60)
    return f"{hh} h {mm:02d} min" if hh else f"{mm} min"


def fmt_int(n: float) -> str:
    return f"{round(n):,}".replace(",", "\u202f")


def remaining_text(part: dict, u: Usage) -> str:
    a = abs(u.remaining)
    if part["kind"] == "km":
        return f"dépassé de {fmt_int(a)} km" if u.late else f"{fmt_int(a)} km restants"
    if part["kind"] == "h":
        return f"dépassé de {fmt_hours(a)}" if u.late else f"{fmt_hours(a)} restantes"
    return f"dépassé de {fmt_int(a)} j" if u.late else f"{fmt_int(a)} j restants"


def sub_text(part: dict, u: Usage) -> str:
    label = part.get("label") or ""
    if part["kind"] == "km":
        return f"{fmt_int(u.used)} km · {label}"
    if part["kind"] == "h":
        return f"{fmt_hours(u.used)} depuis {label}"
    bits = []
    if part.get("meta"):
        bits.append(part["meta"])
    if part["grp"] == "bike":
        bits.append(f"{fmt_int(u.km)} km")
    bits.append(label)
    return " · ".join(b for b in bits if b)
