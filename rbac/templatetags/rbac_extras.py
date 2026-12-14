from django import template

register = template.Library()


@register.filter
def get_attr(obj, attr_name):
    value = getattr(obj, attr_name, "")
    if callable(value):
        value = value()
        
    if value is None:
        if attr_name == "sub_module" and hasattr(obj, "screen_name"):
            return getattr(obj, "screen_name")
        return "-"
        
    return value

@register.simple_tag(takes_context=True)
def has_permission(context, screen_url, action='view'):
    request = context.get('request')
    if not request:
        return False
    from rbac.utils import has_permission as check_perm
    return check_perm(request.user, screen_url, action)

