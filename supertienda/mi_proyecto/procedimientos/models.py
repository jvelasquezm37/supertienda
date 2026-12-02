from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone

from personas.models import Cliente, Vendedor
from inventario.models import Producto


class Venta(models.Model):
    fecha = models.DateTimeField(default=timezone.now)
    vendedor = models.ForeignKey(
        Vendedor, on_delete=models.PROTECT, related_name='ventas'
    )
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name='compras'
    )

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return f"Venta #{self.pk} - {self.cliente}"

    @property
    def total(self):
        return sum(d.subtotal for d in self.detalles.all())


class DetalleVenta(models.Model):
    venta = models.ForeignKey(
        Venta, on_delete=models.CASCADE, related_name='detalles'
    )
    producto = models.ForeignKey(
        Producto, on_delete=models.PROTECT, related_name='detalles_venta'
    )
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_actual = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
        blank=True,
        help_text='Si se deja vacío, se usa el precio de venta actual del producto.',
    )

    class Meta:
        verbose_name_plural = 'detalles de ventas'
        constraints = [
            models.UniqueConstraint(
                fields=['venta', 'producto'], name='producto_unico_por_venta'
            )
        ]

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"

    @property
    def subtotal(self):
        return self.cantidad * self.precio_actual

    def save(self, *args, **kwargs):
        # Guarda el precio vigente al momento de la venta si no se indicó
        if self.precio_actual is None:
            self.precio_actual = self.producto.precio_venta
        super().save(*args, **kwargs)