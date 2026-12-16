from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

app_name = 'shopping'

urlpatterns = [
    path(
        'accounts/login/',
        views.SmartCartLoginView.as_view(),
        name='login',
    ),
    path(
        'accounts/logout/',
        LogoutView.as_view(next_page='shopping:login'),
        name='logout',
    ),
    path('', views.dashboard, name='dashboard'),
    path('list/', views.shopping_list, name='shopping_list'),
    path('insights/', views.insights, name='insights'),
    path('store/', views.store, name='store'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path(
        'cart/items/<int:item_id>/adjust/',
        views.cart_item_adjust,
        name='cart_item_adjust',
    ),
    path(
        'cart/items/<int:item_id>/remove/',
        views.cart_item_remove,
        name='cart_item_remove',
    ),
    path(
        'cart/items/<int:item_id>/to-list/',
        views.cart_item_to_list,
        name='cart_item_to_list',
    ),
    path('items/create/', views.item_create, name='item_create'),
    path('items/<int:item_id>/update/', views.item_update, name='item_update'),
    path('items/<int:item_id>/toggle/', views.item_toggle, name='item_toggle'),
    path('items/<int:item_id>/delete/', views.item_delete, name='item_delete'),
    path('budget/update/', views.budget_update, name='budget_update'),
    path('suggestions/add/', views.suggestion_add, name='suggestion_add'),
]
