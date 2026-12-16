from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def money(value):
    amount = Decimal(str(value or 0))
    formatted = f'{abs(amount):.2f}'
    whole, fractional = formatted.split('.')

    if len(whole) > 3:
        last_three = whole[-3:]
        leading = whole[:-3]
        groups = []
        while leading:
            groups.insert(0, leading[-2:])
            leading = leading[:-2]
        whole = f'{",".join(groups)},{last_three}'

    sign = '-' if amount < 0 else ''
    return f'{sign}₹{whole}.{fractional}'
