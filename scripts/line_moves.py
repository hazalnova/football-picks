"""Did the sportsbooks' line move toward the model after its pick? ("Beating the closing line.")

When a model disagrees with a line and the line later moves its way, the bettors and bookmakers who set the closing
line came around to the model's number. Over many games that's the standard sign that a model knows something,
and it's much less noisy than wins and losses. top_picks.py calls summary() for each league and puts the result in
data/app_data/top_picks.json for the website.

For each game, from the pick logs:
- the model's number and the line when the model first made its pick (NFL: the first_ columns kept when a later run
  replaced the pick; college: the first pick, which is the one that counts),
- the closing line (NFL: nflverse's closing line; college: the last line a run saw before kickoff).
The model's side is the one its number favors against the first line. "Toward" means the closing line moved to
that side, and "points" is how far, on average, counting moves away as negative.
"""
import csv

GAP = 3.0     # the "model differed by 3+ points" group


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _first_picks(rows, model_col, line_col, first_model_col, first_line_col, elo_prefix):
    """For each game, the earliest logged pick of the non-Elo model that has model_col."""
    out = {}
    for r in rows:
        if r["model"].startswith(elo_prefix) or _num(r.get(model_col)) is None:
            continue
        model = _num(r.get(first_model_col)) if first_model_col and _num(r.get(first_model_col)) is not None else _num(r[model_col])
        line = _num(r.get(first_line_col)) if first_line_col and _num(r.get(first_line_col)) is not None else _num(r.get(line_col))
        when = r.get("first_logged_at_et") or r["logged_at_et"]
        if line is None:
            continue
        g = r["game_id"]
        if g not in out or when < out[g]["when"]:
            out[g] = {"when": when, "model": model, "line": line, "season": r["season"], "week": r["week"]}
    return out


def _summary(picks, closing):
    games = toward = away = 0
    points = 0.0
    big = {"games": 0, "toward": 0, "away": 0, "points": 0.0}
    for g, p in picks.items():
        close = closing.get(g)
        gap = p["model"] - p["line"]
        if close is None or gap == 0:
            continue
        move = (close - p["line"]) * (1 if gap > 0 else -1)        # positive = toward the model
        for bucket in ([None, big] if abs(gap) >= GAP else [None]):
            if bucket is None:
                games += 1
                toward += move > 0
                away += move < 0
                points += move
            else:
                bucket["games"] += 1
                bucket["toward"] += move > 0
                bucket["away"] += move < 0
                bucket["points"] += move
    def done(n, t, a, pts):
        return {"games": n, "toward": t, "away": a, "unmoved": n - t - a, "avg_points": round(pts / n, 2) if n else None}
    return {"all": done(games, toward, away, points), "gap3": done(big["games"], big["toward"], big["away"], big["points"])}


def summary(log_path, season, closing_spread="closing_spread", closing_total="closing_total"):
    """Spreads and totals for one league's pick log, this season."""
    if not log_path.exists():
        return None
    with open(log_path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r.get("season") == str(season)]
    if not rows or closing_spread not in rows[0]:
        return None
    elo = "cfb_elo" if "ncaa" in log_path.name else "elo_v1"
    out = {}
    for kind, model_col, line_col, close_col in (("spread", "model_spread", "market_spread", closing_spread),
                                                  ("total", "model_total", "market_total", closing_total)):
        picks = _first_picks(rows, model_col, line_col, f"first_{model_col}", f"first_{line_col}", elo)
        closing = {}
        for r in rows:
            c = _num(r.get(close_col))
            if c is not None and (r.get("result") or "") != "":          # only games that have been played
                closing[r["game_id"]] = c
        out[kind] = _summary(picks, closing)
    return out if out["spread"]["all"]["games"] or out["total"]["all"]["games"] else {"spread": None, "total": None, "empty": True}
