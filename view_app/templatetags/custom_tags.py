# from django import template
#
# register = template.Library()
#
# # Inputlarga class qo‘shish uchun
# @register.filter(name='add_class')
# def add_class(field, css_class):
#     return field.as_widget(attrs={"class": css_class})
#
#
# # Dictionarydan qiymat olish uchun
# @register.filter(name='get_item')
# def get_item(dictionary, key):
#     """Template ichida {{ dict|get_item:key }} deb ishlatish uchun"""
#     if isinstance(dictionary, dict):
#         return dictionary.get(key)
#     return None


# from django import template
#
# register = template.Library()
#
# @register.filter(name='add_class')
# def add_class(field, css_class):
#     try:
#         return field.as_widget(attrs={"class": css_class})
#     except AttributeError:
#         # agar allaqachon string bo'lsa, uni shunchaki qaytar
#         return field


# from django import template
#
# register = template.Library()
#
# @register.filter
# def get_item(dictionary, key):
#     return dictionary.get(key)


from django import template

register = template.Library()

@register.filter
def add_class(field, css_class):
    """
    Django form field-ga class qo'shish uchun xavfsiz filter.
    Agar string bo'lsa, shunchaki qaytaradi.
    """
    try:
        return field.as_widget(attrs={"class": css_class})
    except AttributeError:
        return field  # allaqachon rendered string bo'lsa

@register.filter
def get_item(dictionary, key):
    """
    Dictionarydan qiymat olish uchun.
    Template ichida: {{ dict|get_item:key }}
    """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None
