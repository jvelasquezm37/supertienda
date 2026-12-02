

# Register your models here.

from django.contrib import admin
from .models import Comentario


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'contenido_corto', 'fecha', 'activo')
    list_filter = ('activo', 'fecha')
    list_editable = ('activo',)
    search_fields = ('nombre', 'contenido')
    readonly_fields = ('fecha',)
    actions = ['aprobar_comentarios', 'desactivar_comentarios']

    @admin.display(description='Contenido')
    def contenido_corto(self, obj):
        return obj.contenido[:60] + ('...' if len(obj.contenido) > 60 else '')

    @admin.action(description='Aprobar comentarios seleccionados', permissions=['change'])
    def aprobar_comentarios(self, request, queryset):
        queryset.update(activo=True)

    @admin.action(description='Desactivar comentarios seleccionados', permissions=['change'])
    def desactivar_comentarios(self, request, queryset):
        queryset.update(activo=False)