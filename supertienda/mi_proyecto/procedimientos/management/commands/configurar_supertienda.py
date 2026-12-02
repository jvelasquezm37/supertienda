"""Configura los roles (grupos y permisos) y el tema visual azul de SuperTienda.

Uso:
    python manage.py configurar_supertienda

Ejecútelo después de "migrate" (también en una base de datos nueva, por ejemplo
PostgreSQL). Es seguro ejecutarlo varias veces: siempre deja todo según el caso.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from admin_interface.models import Theme

# App a la que pertenece cada modelo
APP_DE = {
    'producto': 'inventario',
    'cliente': 'personas',
    'vendedor': 'personas',
    'comentario': 'inicio',
    'venta': 'procedimientos',
    'detalleventa': 'procedimientos',
}

TODOS = ('view', 'add', 'change', 'delete')

# Inciso 6 del caso: qué puede hacer cada rol sobre cada modelo
ROLES = {
    # 6.1 Supervisores: crear, ver, editar y eliminar todos los registros
    'Supervisor': {
        'producto': TODOS,
        'cliente': TODOS,
        'vendedor': TODOS,
        'comentario': TODOS,
        'venta': TODOS,
        'detalleventa': TODOS,
    },
    # 6.2 Vendedores
    'vendedor': {
        'venta': ('view', 'add'),                    # 6.2.1 ver y crear (no editar ni eliminar)
        'detalleventa': ('view', 'add', 'change'),   # 6.2.2 ver, crear y editar (no eliminar)
        'cliente': ('view', 'add', 'change'),        # 6.2.3 ver, crear y editar (no eliminar)
        'vendedor': ('view',),                       # 6.2.4 solo ver
        'comentario': ('view',),                     # 6.2.5 solo ver
        'producto': ('view',),                       # no se menciona: solo consulta (necesaria para vender)
    },
}

# Inciso 10: tema del sitio administrativo en azules y blancos
TEMA = {
    'title': 'SuperTienda',
    'title_visible': True,
    'title_color': '#FFFFFF',
    'css_header_background_color': '#1D4ED8',
    'css_header_text_color': '#E0F2FE',
    'css_header_link_color': '#FFFFFF',
    'css_header_link_hover_color': '#BAE6FD',
    'css_module_background_color': '#2563EB',
    'css_module_text_color': '#FFFFFF',
    'css_module_link_color': '#FFFFFF',
    'css_module_link_hover_color': '#E0F2FE',
    'css_module_background_selected_color': '#DBEAFE',
    'css_module_link_selected_color': '#1E3A8A',
    'css_generic_link_color': '#1D4ED8',
    'css_generic_link_hover_color': '#0EA5E9',
    'css_generic_link_active_color': '#0284C7',
    'css_save_button_background_color': '#1D4ED8',
    'css_save_button_background_hover_color': '#1E40AF',
    'css_save_button_text_color': '#FFFFFF',
}


class Command(BaseCommand):
    help = 'Crea los grupos Supervisor y vendedor con sus permisos y aplica el tema azul del admin.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.configurar_roles()
        self.configurar_tema()
        self.stdout.write(self.style.SUCCESS('Listo: roles y tema configurados.'))

    def permiso(self, accion, modelo):
        try:
            return Permission.objects.get(
                content_type__app_label=APP_DE[modelo],
                codename=f'{accion}_{modelo}',
            )
        except Permission.DoesNotExist:
            raise CommandError(
                f'No existe el permiso "{accion}_{modelo}". '
                'Ejecute primero: python manage.py migrate'
            )

    def configurar_roles(self):
        Usuario = get_user_model()
        for nombre, matriz in ROLES.items():
            grupo, _ = Group.objects.get_or_create(name=nombre)
            # set() deja EXACTAMENTE estos permisos (quita cualquier otro que tuviera)
            grupo.permissions.set([
                self.permiso(accion, modelo)
                for modelo, acciones in matriz.items()
                for accion in acciones
            ])
            # Quien pertenece a un rol es personal de la tienda: debe poder entrar al admin
            activados = Usuario.objects.filter(groups=grupo, is_staff=False).update(is_staff=True)
            self.stdout.write(
                f'Grupo "{nombre}": {grupo.permissions.count()} permisos'
                + (f', {activados} usuario(s) marcados como staff' if activados else '')
            )

    def configurar_tema(self):
        tema, _ = Theme.objects.update_or_create(
            name='SuperTienda', defaults={**TEMA, 'active': True}
        )
        Theme.objects.exclude(pk=tema.pk).update(active=False)
        self.stdout.write('Tema visual "SuperTienda" activado.')
