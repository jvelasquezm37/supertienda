from decimal import Decimal

from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db.models import DecimalField, ExpressionWrapper, F, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Venta, DetalleVenta
from .utils import convertir_a_PDF


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 1
    autocomplete_fields = ('producto',)
    fields = ('producto', 'cantidad', 'precio_actual', 'subtotal')
    readonly_fields = ('subtotal',)

    @admin.display(description='Subtotal')
    def subtotal(self, obj):
        # En filas nuevas aún no hay datos con los que calcular
        if obj.pk:
            return f"Q {obj.subtotal:.2f}"
        return '—'


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('id', 'fecha', 'cliente', 'vendedor', 'total_venta', 'factura')
    list_filter = ('fecha', 'vendedor')
    search_fields = (
        'cliente__nombres', 'cliente__apellidos', 'cliente__dpi',
        'vendedor__nombres', 'vendedor__apellidos',
    )
    date_hierarchy = 'fecha'
    autocomplete_fields = ('cliente', 'vendedor')
    inlines = [DetalleVentaInline]
    list_select_related = ('cliente', 'vendedor')
    list_per_page = 25
    actions = ['generar_informe_pdf']

    def get_queryset(self, request):
        # Total de cada venta = suma de (cantidad × precio unitario) de sus detalles,
        # calculado por la base de datos en la misma consulta de la lista.
        subtotal = ExpressionWrapper(
            F('detalles__cantidad') * F('detalles__precio_actual'),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )
        return super().get_queryset(request).annotate(
            total_calculado=Coalesce(
                Sum(subtotal),
                Value(Decimal('0.00')),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )

    @admin.display(description='Total (Q)', ordering='total_calculado')
    def total_venta(self, obj):
        return f"Q {obj.total_calculado:.2f}"

    # ---- Punto 8: factura en PDF de una venta ----

    def get_urls(self):
        urls = super().get_urls()
        nombre = f'{self.opts.app_label}_{self.opts.model_name}_factura'
        propias = [
            path(
                '<int:venta_id>/factura/',
                self.admin_site.admin_view(self.factura_pdf),
                name=nombre,
            ),
        ]
        # Las URLs propias van primero para que no las capture '<object_id>/'
        return propias + urls

    @admin.display(description='Factura')
    def factura(self, obj):
        url = reverse('admin:procedimientos_venta_factura', args=[obj.pk])
        return format_html('<a href="{}" target="_blank">Generar PDF</a>', url)

    def factura_pdf(self, request, venta_id):
        venta = get_object_or_404(
            Venta.objects.select_related('cliente', 'vendedor'), pk=venta_id
        )
        if not self.has_view_permission(request, venta):
            raise PermissionDenied

        detalles = venta.detalles.select_related('producto').order_by('pk')
        contexto = {
            'venta': venta,
            'detalles': detalles,
            'total': sum(d.subtotal for d in detalles),
        }
        respuesta = convertir_a_PDF('procedimientos/factura_venta.html', contexto)
        respuesta['Content-Disposition'] = (
            f'inline; filename="factura_venta_{venta.pk}.pdf"'
        )
        return respuesta

    # ---- Punto 9: informe en PDF de las ventas seleccionadas ----

    @admin.action(description='Generar informe PDF de las ventas seleccionadas')
    def generar_informe_pdf(self, request, queryset):
        ventas = list(
            queryset.select_related('cliente', 'vendedor')
            .prefetch_related('detalles')
            .order_by('fecha', 'pk')
        )
        if not ventas:
            self.message_user(
                request, 'Seleccione al menos una venta.', messages.WARNING
            )
            return None

        contexto = {
            'ventas': ventas,
            'cantidad': len(ventas),
            'total_general': sum(v.total for v in ventas),
        }
        respuesta = convertir_a_PDF('procedimientos/informe_ventas.html', contexto)
        respuesta['Content-Disposition'] = 'inline; filename="informe_ventas.pdf"'
        return respuesta


@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    list_display = ('venta', 'producto', 'cantidad', 'precio_actual', 'subtotal_detalle')
    list_select_related = ('venta__cliente', 'producto')
    list_filter = ('producto',)
    search_fields = ('producto__nombre', 'producto__codigo')
    autocomplete_fields = ('venta', 'producto')

    @admin.display(description='Subtotal (Q)')
    def subtotal_detalle(self, obj):
        # cantidad × precio unitario (precio_actual)
        return f"Q {obj.subtotal:.2f}"
