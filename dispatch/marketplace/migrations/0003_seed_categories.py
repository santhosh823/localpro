from django.db import migrations

DEFAULT_CATEGORIES = [
    'Electrician',
    'Plumber',
    'Tutor',
    'Carpenter',
    'Cleaner',
    'AC Repair',
    'Painter',
    'Appliance Repair',
]


def seed_categories(apps, schema_editor):
    Category = apps.get_model('marketplace', 'Category')
    for name in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(name=name)


def unseed_categories(apps, schema_editor):
    Category = apps.get_model('marketplace', 'Category')
    Category.objects.filter(name__in=DEFAULT_CATEGORIES, providers__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0002_accounts'),
    ]

    operations = [
        migrations.RunPython(seed_categories, unseed_categories),
    ]
