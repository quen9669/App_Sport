"""The accepted plans as an iCalendar file (.ics) to import in Google Agenda, Outlook...

All-day events, one per session, with the session's emoji in the title (the same ones as
the app). It is a snapshot, not a live subscription: after moving sessions, export again.
"""

from datetime import date, datetime, timedelta

from app.db.models import CoachPlan

EMOJIS = {
    "run": "🏃",
    "ride": "🚴",
    "strength": "🏋️",
    "class": "🤸",
    "walk": "🚶",
    "mobility": "🧘",
    "rest": "😴",
    "ski": "🎿",
    "other": "✳️",
}


def _text(value: str) -> str:
    """Escape a TEXT value (RFC 5545: backslash, semicolon, comma, newline)."""
    escaped = value.replace("\\", "\\\\").replace(";", r"\;").replace(",", "\\,")
    return escaped.replace("\r", "").replace("\n", "\\n")


def _description(session: dict[str, object]) -> str:
    lines = [str(session.get("details", ""))]
    exercises = session.get("exercises")
    if isinstance(exercises, list):
        for item in exercises:
            amount = f"{item['reps']} reps" if item.get("reps") else f"{item.get('duration_s')} s"
            lines.append(f"- {item['name']} : {item['sets']} × {amount}")
    if session.get("travel"):
        lines.append(f"Version déplacement : {session['travel']}")
    return "\n".join(line for line in lines if line)


def build_ics(plans: list[CoachPlan], now: datetime) -> str:
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//App Sport//Plan//FR",
        "CALSCALE:GREGORIAN",
    ]
    for plan in plans:
        for i, session in enumerate(plan.days):
            day = date.fromisoformat(session["day"])
            title = f"{EMOJIS.get(session['kind'], '✳️')} {session['title']}"
            if session.get("done"):
                title = f"✅ {title}"
            lines += [
                "BEGIN:VEVENT",
                f"UID:plan{plan.id}-{i}@app-sport",
                f"DTSTAMP:{stamp}",
                f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
                f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
                f"SUMMARY:{_text(title)}",
                f"DESCRIPTION:{_text(_description(session))}",
                "END:VEVENT",
            ]
    lines.append("END:VCALENDAR")
    # CRLF is what the format asks for; long lines are left unfolded (calendars accept them).
    return "\r\n".join(lines) + "\r\n"
