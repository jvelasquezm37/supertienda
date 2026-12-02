from django.db import models

# Create your models here


class Comentario(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    nombre = models.CharField(max_length=100, blank=True)
    contenido = models.TextField()
    activo = models.BooleanField(
        default=False,
        help_text='Marcar para que el comentario se muestre en la página principal.'
    )

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        estado = 'Activo' if self.activo else 'Inactivo'
        return f"{self.nombre or 'Anónimo'} - {self.fecha:%d/%m/%Y} ({estado})"