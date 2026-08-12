from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_ICONS = {
    'Electrician': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M13 2 4 14h6l-1 8 9-12h-6z" stroke-linejoin="round"/></svg>',
    'Plumber': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 3h6v5a3 3 0 0 0 3 3h3v10h-8v-6H6z" stroke-linejoin="round"/><path d="M6 3v6H3"/></svg>',
    'Tutor': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 6.5 12 3l10 3.5-10 3.5-10-3.5Z" stroke-linejoin="round"/><path d="M6 9v6c2 2 10 2 12 0V9"/></svg>',
    'Carpenter': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="m3 21 8-8"/><path d="M13.5 10.5 20 4l1 1-6.5 6.5"/><path d="m9 15-4 4-2-2 4-4"/></svg>',
    'Cleaner': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M9 3 6 8h9L12 3z" stroke-linejoin="round"/><path d="M6 8h9l-1.5 12a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1L6 8Z" stroke-linejoin="round"/></svg>',
    'AC Repair': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="6" width="18" height="7" rx="1"/><path d="M6 13v3M10 13v4M14 13v3M18 13v4"/></svg>',
    'Painter': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M18 3 9 12l-2 5 5-2 9-9-3-3Z" stroke-linejoin="round"/><path d="M4 21c1-3 2-4 4-4"/></svg>',
    'Appliance Repair': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="5" y="2" width="14" height="20" rx="1"/><circle cx="12" cy="7" r="1.6"/><path d="M8 13h8M8 17h8"/></svg>',
}

_DEFAULT_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/></svg>'


@register.filter
def category_icon(name):
    return mark_safe(_ICONS.get(name, _DEFAULT_ICON))


@register.filter
def star_range(rating):
    try:
        return range(int(round(float(rating))))
    except (TypeError, ValueError):
        return range(0)


@register.filter
def empty_star_range(rating):
    try:
        return range(5 - int(round(float(rating))))
    except (TypeError, ValueError):
        return range(5)
