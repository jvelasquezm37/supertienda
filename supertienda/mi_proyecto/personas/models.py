from django.db import models
from django.core.validators import RegexValidator

dpi_validator = RegexValidator(
    regex=r'^\d{13}$',
    message='El DPI debe contener exactamente 13 dígitos numéricos.'
)


class Persona(models.Model):
    dpi = models.CharField(
        max_length=13, unique=True, validators=[dpi_validator]
    )
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    telefonos = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=255)
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ['apellidos', 'nombres']

    def __str__(self):
        return f"{self.nombres} {self.apellidos}"


class Cliente(Persona):
    pass


class Vendedor(Persona):
    class Meta(Persona.Meta):
        verbose_name_plural = 'vendedores'