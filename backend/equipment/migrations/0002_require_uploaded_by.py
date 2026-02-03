# Generated migration for requiring uploaded_by field

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def set_default_user(apps, schema_editor):
    """
    Assign datasets without users to the first superuser or delete them
    """
    Dataset = apps.get_model('equipment', 'Dataset')
    User = apps.get_model('auth', 'User')
    
    # Get datasets without users
    datasets_without_user = Dataset.objects.filter(uploaded_by__isnull=True)
    
    if datasets_without_user.exists():
        # Try to get the first superuser
        first_superuser = User.objects.filter(is_superuser=True).first()
        
        if first_superuser:
            # Assign to first superuser
            datasets_without_user.update(uploaded_by=first_superuser)
        else:
            # If no superuser exists, delete orphaned datasets
            datasets_without_user.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('equipment', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # First, set a default user for existing NULL values
        migrations.RunPython(set_default_user, reverse_code=migrations.RunPython.noop),
        
        # Then alter the field to be non-nullable
        migrations.AlterField(
            model_name='dataset',
            name='uploaded_by',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                to=settings.AUTH_USER_MODEL
            ),
        ),
    ]
