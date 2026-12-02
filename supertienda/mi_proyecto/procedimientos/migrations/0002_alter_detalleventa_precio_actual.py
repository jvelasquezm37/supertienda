import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('procedimientos', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='detalleventa',
            name='precio_actual',
            field=models.DecimalField(blank=True, decimal_places=2, help_text='Si se deja vacío, se usa el precio de venta actual del producto.', max_digits=10, validators=[django.core.validators.MinValueValidator(0)]),
        ),
    ]
