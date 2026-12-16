from django.contrib import admin

from .models import (
    CartItem,
    Product,
    ShoppingBudget,
    ShoppingCart,
    ShoppingCategory,
    ShoppingItem,
)


@admin.register(ShoppingCategory)
class ShoppingCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'color')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(ShoppingItem)
class ShoppingItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'quantity', 'price', 'purchased', 'updated_at')
    list_filter = ('category', 'purchased')
    search_fields = ('name',)


@admin.register(ShoppingBudget)
class ShoppingBudgetAdmin(admin.ModelAdmin):
    list_display = ('name', 'amount', 'updated_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'unit', 'available')
    list_filter = ('category', 'available')
    search_fields = ('name', 'category__name')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'updated_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'cart', 'quantity', 'updated_at')
    list_filter = ('product__category',)
    search_fields = ('product__name',)
