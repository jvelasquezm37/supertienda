from django.contrib import admin

from .models import Cliente, Vendedor


class PersonaAdmin(admin.ModelAdmin):
    list_display = (
        'dpi', 'apellidos', 'nombres', 'telefonos', 'email', 'activo',
    )
    list_filter = ('activo',)
    search_fields = ('dpi', 'nombres', 'apellidos', 'email', 'telefonos')
    list_editable = ('activo',)
    list_per_page = 25
    fieldsets = (
        ('Identificación', {'fields': ('dpi', 'nombres', 'apellidos')}),
        ('Contacto', {'fields': ('telefonos', 'email', 'direccion')}),
        ('Estado', {'fields': ('activo',)}),
    )


@admin.register(Cliente)
class ClienteAdmin(PersonaAdmin):
    pass


@admin.register(Vendedor)
class VendedorAdmin(PersonaAdmin):
    pass