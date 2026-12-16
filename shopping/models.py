from django.core.validators import MinValueValidator
from django.conf import settings
from django.db import models


class ShoppingCategory(models.Model):
    name = models.CharField(max_length=32, unique=True)
    slug = models.SlugField(max_length=40, unique=True)
    color = models.CharField(max_length=7, default='#7389ff')
    icon = models.CharField(max_length=8, default='🛒')

    class Meta:
        ordering = ('name',)
        verbose_name_plural = 'shopping categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        ShoppingCategory,
        on_delete=models.PROTECT,
        related_name='products',
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    unit = models.CharField(max_length=40)
    image = models.URLField(max_length=500)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ('category__name', 'name')
        constraints = [
            models.UniqueConstraint(
                fields=('category', 'name'),
                name='unique_product_name_per_category',
            ),
        ]

    def __str__(self):
        return self.name


class ShoppingCart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shopping_cart',
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Shopping cart #{self.pk}'


class CartItem(models.Model):
    cart = models.ForeignKey(
        ShoppingCart,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('product__name',)
        constraints = [
            models.UniqueConstraint(
                fields=('cart', 'product'),
                name='unique_product_per_cart',
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1) & models.Q(quantity__lte=999),
                name='cart_item_quantity_1_to_999',
            ),
        ]

    @property
    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f'{self.quantity} × {self.product.name}'


class ShoppingItem(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shopping_items',
        null=True,
    )
    name = models.CharField(max_length=70)
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    category = models.ForeignKey(
        ShoppingCategory,
        on_delete=models.PROTECT,
        related_name='items',
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    purchased = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('purchased', 'name')

    def __str__(self):
        return self.name

    @property
    def total_price(self):
        return self.price * self.quantity


class ShoppingBudget(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shopping_budget',
        null=True,
    )
    name = models.CharField(max_length=40, default='Monthly plan')
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-updated_at',)
        verbose_name = 'shopping budget'
        verbose_name_plural = 'shopping budgets'

    def __str__(self):
        return f'{self.name}: ₹{self.amount}'
