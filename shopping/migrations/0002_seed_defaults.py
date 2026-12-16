from decimal import Decimal

from django.db import migrations


CATEGORIES = [
    ('Groceries', 'groceries', '#7389ff', '🛒'),
    ('Vegetables', 'vegetables', '#50b987', '🥬'),
    ('Fruits', 'fruits', '#ffac62', '🍊'),
    ('Electronics', 'electronics', '#a184e8', '🔌'),
    ('Personal Care', 'personal-care', '#eb83a6', '🧴'),
    ('Household', 'household', '#57b9c9', '🧺'),
]

ITEMS = [
    ('Oat milk', 2, 'groceries', '4.50', True),
    ('Avocados', 4, 'fruits', '1.75', True),
    ('Baby spinach', 1, 'vegetables', '3.49', False),
    ('Whole bean coffee', 1, 'groceries', '14.99', False),
    ('Dish soap', 1, 'household', '5.25', False),
    ('Daily shampoo', 1, 'personal-care', '8.99', False),
]


def seed_defaults(apps, schema_editor):
    ShoppingBudget = apps.get_model('shopping', 'ShoppingBudget')
    ShoppingCategory = apps.get_model('shopping', 'ShoppingCategory')
    ShoppingItem = apps.get_model('shopping', 'ShoppingItem')
    database = schema_editor.connection.alias

    for name, slug, color, icon in CATEGORIES:
        ShoppingCategory.objects.using(database).get_or_create(
            slug=slug,
            defaults={'name': name, 'color': color, 'icon': icon},
        )

    category_by_slug = {
        category.slug: category
        for category in ShoppingCategory.objects.using(database).all()
    }
    for name, quantity, category_slug, price, purchased in ITEMS:
        ShoppingItem.objects.using(database).get_or_create(
            name=name,
            defaults={
                'quantity': quantity,
                'category': category_by_slug[category_slug],
                'price': Decimal(price),
                'purchased': purchased,
            },
        )

    ShoppingBudget.objects.using(database).get_or_create(
        pk=1,
        defaults={'name': 'Monthly plan', 'amount': Decimal('240.00')},
    )


class Migration(migrations.Migration):

    dependencies = [
        ('shopping', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_defaults, migrations.RunPython.noop),
    ]
