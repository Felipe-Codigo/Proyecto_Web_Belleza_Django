#crud_app /forms.py
from django import forms
from .models import Producto
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


class ProductoForm(forms.ModelForm):
    # Hacer el campo imagen opcional
    imagen = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'marca', 'categoria', 'especificaciones', 'stock', 'imagen']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            # Allow decimal input with two decimal precision in the UI
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control'}),
            'especificaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def clean_precio(self):
        """Ensure price has no more than 2 decimal places. Quantize (round) to 2 decimals.

        If the user submits more than 2 decimals, we round to 2 decimals (half up).
        """
        precio = self.cleaned_data.get('precio')
        if precio in (None, ''):
            return precio

        # Normalize string inputs that may contain thousand separators or commas as decimal
        def normalize_number_string(val):
            s = str(val).strip()
            # remove spaces
            s = s.replace(' ', '')

            # If both separators are present, decide which one is decimal by position
            if s.count(',') > 0 and s.count('.') > 0:
                if s.rfind(',') > s.rfind('.'):
                    # Format like '1.234,56' -> '.' thousands, ',' decimal
                    s = s.replace('.', '')
                    s = s.replace(',', '.')
                else:
                    # Format like '1,234.56' -> ',' thousands, '.' decimal
                    s = s.replace(',', '')
            elif s.count(',') > 0:
                # Only comma present. If there are exactly 2 digits after the comma, treat as decimal
                parts = s.split(',')
                if len(parts[-1]) == 2:
                    s = s.replace('.', '')
                    s = s.replace(',', '.')
                else:
                    # Probably thousands separator like '48,900' -> remove commas
                    s = s.replace(',', '')
            elif s.count('.') > 0:
                # Only dot present. If there are exactly 2 digits after the dot, treat as decimal
                parts = s.split('.')
                if len(parts[-1]) == 2:
                    # keep as is (decimal point)
                    pass
                else:
                    # Probably thousands separator like '48.900' -> remove dots
                    s = s.replace('.', '')

            return s

        norm = normalize_number_string(precio)

        try:
            dec = Decimal(norm)
        except (InvalidOperation, TypeError, ValueError):
            raise forms.ValidationError('Ingrese un precio válido. Ej: 48900, 48.900,00 o 48900.00')

        # Quantize to 2 decimal places using ROUND_HALF_UP
        quantized = dec.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return quantized

class CheckoutForm(forms.Form):
    direccion = forms.CharField(label='Dirección de envío', max_length=200, widget=forms.TextInput(attrs={'class': 'form-control'}))
    telefono = forms.CharField(label='Teléfono de contacto', max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))