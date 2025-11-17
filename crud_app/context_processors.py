from .models import Producto

def categorias_disponibles(request):
    """
    Context processor para obtener todas las categorías únicas de productos
    """
    categorias = Producto.objects.filter(stock__gt=0).values_list('categoria', flat=True).distinct().order_by('categoria')
    return {
        'categorias_menu': categorias
    }
