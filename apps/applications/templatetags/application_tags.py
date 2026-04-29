from django import template

register = template.Library()

@register.filter
def split(value, delimiter):
    """Split a string by the given delimiter."""
    if value is None:
        return []
    try:
        return [item.strip() for item in str(value).split(str(delimiter))]
    except Exception:
        return []
