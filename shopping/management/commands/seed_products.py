from django.core.management.base import BaseCommand

from shopping.models import Product, ShoppingCategory


CATEGORY_DATA = (
    ('Fruits', 'fruits', '#ffac62', '🍊'),
    ('Vegetables', 'vegetables', '#69b998', '🥬'),
    ('Groceries', 'groceries', '#7389ff', '🛒'),
    ('Dairy Products', 'dairy-products', '#9a88df', '🥛'),
    ('Snacks and Beverages', 'snacks-and-beverages', '#e89b63', '🥨'),
    ('Personal Care', 'personal-care', '#e88399', '🧴'),
    ('Household Essentials', 'household-essentials', '#708ba6', '🧼'),
)

PRODUCT_DATA = (
    ('apples', 'Kashmir Red Apples', 'fruits', '189.00', '1 kg', 'photo-1560806887-1e4cd0b6cbd6'),
    ('bananas', 'Robusta Bananas', 'fruits', '59.00', '1 dozen', 'photo-1571771894821-ce9b6c11b08e'),
    ('alphonso-mangoes', 'Alphonso Mangoes', 'fruits', '249.00', '1 kg', 'photo-1553279768-865429fa0078'),
    ('oranges', 'Nagpur Oranges', 'fruits', '99.00', '1 kg', 'photo-1547514701-42782101795e'),
    ('strawberries', 'Fresh Strawberries', 'fruits', '119.00', '250 g', 'photo-1464965911861-746a04b4bca6'),
    ('avocado', 'Creamy Avocado', 'fruits', '89.00', '1 pc', 'photo-1523049673857-eb18f1d7b578'),
    ('green-grapes', 'Green Seedless Grapes', 'fruits', '119.00', '500 g', 'photo-1537640538966-79f369143f8f'),
    ('watermelon', 'Sweet Watermelon', 'fruits', '45.00', '1 kg', 'photo-1587049352851-8d4e89133924'),
    ('tomatoes', 'Farm Fresh Tomatoes', 'vegetables', '35.00', '1 kg', 'photo-1546094096-0df4bcaaa337'),
    ('red-onions', 'Red Onions', 'vegetables', '42.00', '1 kg', 'photo-1508747703725-719777637510'),
    ('potatoes', 'Everyday Potatoes', 'vegetables', '32.00', '1 kg', 'photo-1518977676601-b53f82aba655'),
    ('carrots', 'Sweet Orange Carrots', 'vegetables', '55.00', '1 kg', 'photo-1445282768818-728615cc910a'),
    ('spinach', 'Baby Spinach', 'vegetables', '30.00', '1 bunch', 'photo-1576045057995-568f588f82fb'),
    ('broccoli', 'Green Broccoli', 'vegetables', '89.00', '1 pc', 'photo-1459411621453-7b03977f4bfc'),
    ('capsicum', 'Green Capsicum', 'vegetables', '64.00', '1 kg', 'photo-1563565375-f3fdfdbefa83'),
    ('basmati-rice', 'Premium Basmati Rice', 'groceries', '179.00', '1 kg', 'photo-1586201375761-83865001e31c'),
    ('whole-wheat-atta', 'Whole Wheat Atta', 'groceries', '68.00', '1 kg', 'photo-1627485937980-221c88ac04f9'),
    ('toor-dal', 'Unpolished Toor Dal', 'groceries', '165.00', '1 kg', 'photo-1515543904379-3d757afe72e4'),
    ('olive-oil', 'Extra Virgin Olive Oil', 'groceries', '599.00', '500 ml', 'photo-1474979266404-7eaacbcd87c5'),
    ('assam-tea', 'Assam Breakfast Tea', 'groceries', '249.00', '250 g', 'photo-1556679343-c7306c1976bc'),
    ('sugar', 'Fine Crystal Sugar', 'groceries', '48.00', '1 kg', 'photo-1581441363689-1f3c3c414635'),
    ('milk', 'Fresh Toned Milk', 'dairy-products', '64.00', '1 L', 'photo-1563636619-e9143da7973b'),
    ('curd', 'Creamy Natural Curd', 'dairy-products', '45.00', '400 g', 'photo-1488477181946-6428a0291777'),
    ('paneer', 'Fresh Malai Paneer', 'dairy-products', '95.00', '200 g', 'photo-1631452180519-c014fe946bc7'),
    ('cheese-slices', 'Cheddar Cheese Slices', 'dairy-products', '145.00', '200 g', 'photo-1486297678162-eb2a19b0a32d'),
    ('butter', 'Salted Table Butter', 'dairy-products', '62.00', '100 g', 'photo-1589985270826-4b7bb135bc9d'),
    ('dark-chocolate', '70% Dark Chocolate', 'snacks-and-beverages', '125.00', '100 g', 'photo-1606313564200-e75d5e30476c'),
    ('masala-chips', 'Classic Masala Chips', 'snacks-and-beverages', '30.00', '1 pack', 'photo-1566478989037-eec170784d0b'),
    ('orange-juice', 'Pressed Orange Juice', 'snacks-and-beverages', '110.00', '1 L', 'photo-1622597467836-f3285f2131b8'),
    ('roasted-almonds', 'Roasted Almonds', 'snacks-and-beverages', '199.00', '200 g', 'photo-1508061253366-f7da158b6d46'),
    ('oat-biscuits', 'Honey Oat Biscuits', 'snacks-and-beverages', '35.00', '1 pack', 'photo-1558961363-fa8fdf82db35'),
    ('hand-wash', 'Gentle Citrus Hand Wash', 'personal-care', '99.00', '250 ml', 'photo-1556228720-195a672e8a03'),
    ('shampoo', 'Nourishing Daily Shampoo', 'personal-care', '229.00', '340 ml', 'photo-1608248543803-ba4f8c70ae0b'),
    ('toothpaste', 'Mint Fresh Toothpaste', 'personal-care', '85.00', '150 g', 'photo-1609840114035-3c981b782dfe'),
    ('body-lotion', 'Daily Moisture Lotion', 'personal-care', '179.00', '200 ml', 'photo-1601049541289-9b1b7bbbfe19'),
    ('dishwashing-liquid', 'Lemon Dishwashing Liquid', 'household-essentials', '119.00', '500 ml', 'photo-1585421514284-efb74c2b69ba'),
    ('laundry-detergent', 'Fresh Linen Detergent', 'household-essentials', '249.00', '1 kg', 'photo-1604187351574-c75ca79f5807'),
    ('paper-towels', 'Soft Paper Towels', 'household-essentials', '99.00', '2 rolls', 'photo-1583947215259-38e31be8751f'),
    ('floor-cleaner', 'Herbal Floor Cleaner', 'household-essentials', '159.00', '1 L', 'photo-1601648764658-cf37e8c89b70'),
)


class Command(BaseCommand):
    help = 'Create or update the SmartCart sample product catalog.'

    def handle(self, *args, **options):
        categories = {}
        for name, slug, color, icon in CATEGORY_DATA:
            category, _ = ShoppingCategory.objects.update_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'color': color,
                    'icon': icon,
                },
            )
            categories[slug] = category

        base_url = 'https://images.unsplash.com/'
        for slug, name, category_slug, price, unit, image_id in PRODUCT_DATA:
            Product.objects.update_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'category': categories[category_slug],
                    'price': price,
                    'unit': unit,
                    'image': f'{base_url}{image_id}?auto=format&fit=crop&w=720&q=82',
                    'available': True,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Product catalog ready: {Product.objects.count()} products '
                f'across {len(categories)} categories.'
            )
        )
