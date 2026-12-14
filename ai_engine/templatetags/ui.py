"""Small UI helpers: {% icon "briefcase" %}, {% ring 72 %}, {{ status|chip }}."""
from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

ICONS = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "file": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M10 21v-3h4v3"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.5 3-5.5 6.5-5.5s6.5 2 6.5 5.5M16 4.5a3.5 3.5 0 0 1 0 7M18 14.8c2 .7 3.5 2.4 3.5 5.2"/>',
    "check": '<path d="M5 12.5 10 17 19 7"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "logout": '<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 17l-5-5 5-5M5 12h11"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "pin": '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "route": '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h6a4 4 0 0 0 0-8h-4a4 4 0 0 1 0-8h6"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16z"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
    "cash": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>',
}


@register.simple_tag
def icon(name, size=18, cls=""):
    return format_html('<svg class="ic {}" width="{}" height="{}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                       'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
                       cls, size, size, mark_safe(ICONS.get(name, "")))


@register.simple_tag
def ring(score, size=64, label=""):
    """Circular match-score gauge. Colour follows the score band."""
    score = max(0, min(100, int(score or 0)))
    r, w = 15.5, 3.4
    c = 2 * 3.14159 * r
    band = "ok" if score >= 75 else "info" if score >= 55 else "warn" if score >= 35 else "bad"
    return format_html(
        '<div class="ring ring-{}" style="--s:{}px" title="AI match score">'
        '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="{}" class="ring-bg" stroke-width="{}"/>'
        '<circle cx="18" cy="18" r="{}" class="ring-fg" stroke-width="{}" stroke-dasharray="{} {}" '
        'transform="rotate(-90 18 18)"/></svg><b>{}</b>{}</div>',
        band, int(size), r, w, r, w, f"{c * score / 100:.1f}", f"{c:.1f}", score,
        format_html("<small>{}</small>", label) if label else "")


TONES = {"APPLIED": "info", "SHORTLISTED": "warn", "INTERVIEW": "accent", "SELECTED": "ok", "REJECTED": "bad",
         "OPEN": "ok", "PENDING": "warn", "CLOSED": "mute", "Strong": "ok", "Good": "info", "Fair": "warn", "Low": "bad"}


@register.filter
def tone(value):
    return TONES.get(str(value), "mute")


@register.filter
def pct(part, whole):
    try:
        return round(100 * float(part) / float(whole)) if float(whole) else 0
    except (TypeError, ValueError):
        return 0


@register.filter
def csv_list(text):
    return [s.strip() for s in (text or "").split(",") if s.strip()]
