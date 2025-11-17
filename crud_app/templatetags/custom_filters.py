from django import template
from decimal import Decimal, InvalidOperation

register = template.Library()


@register.filter(name='formato_precio_cop')
def formato_precio_cop(value):
    """Formatea un número como precio en COP con hasta 2 decimales.

    Ejemplos de salida:
    - 50000 -> $ 50,000.00 COP
    - 1250.5 -> $ 1,250.50 COP
    """
    try:
        # Asegurarnos de manejar Decimals y floats correctamente
        amount = Decimal(value)
        # Formatear con separador de miles y 2 decimales
        # Primero formateamos con separador de miles ',' y decimal '.' (estándar en Python)
        formatted_number = '{:,.2f}'.format(amount)
        # Convertir a formato español: miles = '.', decimales = ','
        # Ej: '1,234.56' -> '1.234,56'
        formatted_number = formatted_number.replace(',', 'X').replace('.', ',').replace('X', '.')
        return f'$ {formatted_number} COP'
    except (InvalidOperation, TypeError, ValueError):
        return value