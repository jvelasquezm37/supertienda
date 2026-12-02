from django.shortcuts import render
from .models import Producto

# Create your views here.
def listaproducto(request):
    # Listar todos los productos
    productos = Producto.objects.all()
    # Definir el diccionario del contexto
    contexto = {
        "productos": productos,
        "titulo": "Listado de productos:"
    }
    # Devolución de la respuesta a render
    return render(request, "productos.html", contexto)