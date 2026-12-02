

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Comentario
# Create your views here.

def inicio(request):
    return render(request, 'inicio/inicio.html')

#cambiar modelo 
def listaComentariosAprobados(request):
    # Listar solo los comentarios aprobados desde el admin
    comentarios = Comentario.objects.filter(activo=True)
    # Definir el diccionario del contexto
    contexto = {
        "comentarios": comentarios,
        "titulo": "Comentarios:"
    }
    # Devolución de la respuesta a render
    return render(request, "comentarios.html", contexto)


def agregarComentario(request):
    mensaje = None

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        contenido = request.POST.get('contenido', '').strip()

        if not contenido:
            mensaje = '¡Error! El comentario no puede estar vacío.'
        elif len(nombre) > 100:
            mensaje = '¡Error! El nombre no puede superar los 100 caracteres.'
        else:
            try:
                # activo=False por defecto: queda pendiente de moderación
                Comentario.objects.create(
                    nombre=nombre,
                    contenido=contenido,
                )
                messages.success(
                    request,
                    '¡Gracias! Tu comentario fue recibido y será publicado una vez sea revisado.'
                )
                return redirect('agregar_comentario')
            except Exception as e:
                mensaje = f'Error al guardar: {str(e)}'

    contexto = {
        'titulo': 'Agregar comentario',
        'mensaje': mensaje,
    }
    return render(request, 'agregar_comentario.html', contexto)
