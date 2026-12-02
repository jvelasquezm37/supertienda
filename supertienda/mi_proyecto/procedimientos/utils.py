from django.http import HttpResponse
# Importar load para cargar plantillas de Django
from django.template.loader import get_template
# Importar el conversor de plantilla (HTML) a PDF
from xhtml2pdf import pisa

def convertir_a_PDF(plantilla, contexto={}):
    # Guarda en una variable el resultado de haber cargado la plantilla
    plantilla_actual = get_template(plantilla)
    # Construir la página de la plantilla, pasando el contexto necesario
    pagina = plantilla_actual.render(contexto)
    # Empezar a definir el tipo de respuesta que se emitirá
    respuesta = HttpResponse(content_type='application/pdf')
    # Configuración del modo de mostrar el contenido, nombre y extensión del archivo
    #respuesta['Content-Disposition'] = 'attachment; filename=lista_estudiantes.pdf'
    # Crear el PDF
    pisa.CreatePDF(pagina, dest=respuesta)
    # Entregar el PDF al navegador
    return respuesta