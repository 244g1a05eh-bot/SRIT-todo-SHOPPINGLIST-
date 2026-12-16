from decimal import Decimal

from django.contrib import messages
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    CartAddForm,
    CartChangeForm,
    ShoppingBudgetForm,
    ShoppingItemForm,
    SmartCartAuthenticationForm,
)
from .models import (
    CartItem,
    Product,
    ShoppingBudget,
    ShoppingCart,
    ShoppingCategory,
    ShoppingItem,
)


DEFAULT_BUDGET = Decimal('240.00')
SUGGESTIONS = {
    'eggs': {
        'name': 'Free-range eggs',
        'category': 'groceries',
        'price': Decimal('85.00'),
    },
    'bananas': {
        'name': 'Bananas',
        'category': 'fruits',
        'price': Decimal('59.00'),
    },
    'olive-oil': {
        'name': 'Olive oil',
        'category': 'groceries',
        'price': Decimal('599.00'),
    },
}
RETURN_VIEWS = {
    'dashboard': 'shopping:dashboard',
    'shopping_list': 'shopping:shopping_list',
    'insights': 'shopping:insights',
    'store': 'shopping:store',
    'cart': 'shopping:cart',
}
CATALOG_CATEGORY_SLUGS = (
    'fruits',
    'vegetables',
    'groceries',
    'dairy-products',
    'snacks-and-beverages',
    'personal-care',
    'household-essentials',
)


class SmartCartLoginView(LoginView):
    template_name = 'registration/login.html'
    authentication_form = SmartCartAuthenticationForm
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        collage_products = []
        seen_categories = set()
        products = Product.objects.filter(available=True).select_related(
            'category'
        ).order_by('category__name', 'name')

        for product in products:
            if product.category_id in seen_categories:
                continue
            seen_categories.add(product.category_id)
            collage_products.append(product)
            if len(collage_products) == 7:
                break

        context['collage_products'] = collage_products
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        self.request.session.set_expiry(
            settings.SESSION_COOKIE_AGE
            if form.cleaned_data.get('remember_me')
            else 0
        )
        return response


def _get_budget(user):
    budget, _ = ShoppingBudget.objects.get_or_create(
        user=user,
        defaults={'name': 'Monthly plan', 'amount': DEFAULT_BUDGET},
    )
    return budget


def _get_cart(user):
    cart, _ = ShoppingCart.objects.get_or_create(user=user)
    return cart


def _page_context(user, active_page):
    categories = list(ShoppingCategory.objects.all())
    items = list(
        ShoppingItem.objects.filter(user=user).select_related('category')
    )
    purchased_items = [item for item in items if item.purchased]
    pending_items = [item for item in items if not item.purchased]
    total = sum((item.total_price for item in items), Decimal('0.00'))
    spent = sum(
        (item.total_price for item in purchased_items),
        Decimal('0.00'),
    )
    budget = _get_budget(user)
    cart = _get_cart(user)
    cart_count = sum(
        CartItem.objects.filter(cart=cart).values_list('quantity', flat=True)
    )
    completion = round(len(purchased_items) / len(items) * 100) if items else 0
    category_data = []

    for category in categories:
        amount = sum(
            (
                item.total_price
                for item in items
                if item.category_id == category.id
            ),
            Decimal('0.00'),
        )
        if amount:
            category_data.append({
                'category': category,
                'amount': amount,
                'percentage': round(amount / total * 100) if total else 0,
            })

    maximum_category_amount = max(
        (entry['amount'] for entry in category_data),
        default=Decimal('0.00'),
    )
    for entry in category_data:
        entry['bar_percent'] = (
            round(entry['amount'] / maximum_category_amount * 100)
            if maximum_category_amount
            else 0
        )
    existing_names = {item.name.casefold() for item in items}
    suggestions = {
        key: suggestion
        for key, suggestion in SUGGESTIONS.items()
        if suggestion['name'].casefold() not in existing_names
    }

    return {
        'active_page': active_page,
        'cart_count': cart_count,
        'categories': categories,
        'items': items,
        'purchased_items': purchased_items,
        'pending_items': pending_items,
        'item_count': len(items),
        'purchased_count': len(purchased_items),
        'pending_count': len(pending_items),
        'total': total,
        'spent': spent,
        'budget': budget,
        'remaining_budget': budget.amount - total,
        'planned_remaining': max(total - spent, Decimal('0.00')),
        'over_budget_amount': max(total - budget.amount, Decimal('0.00')),
        'spendable_budget': max(budget.amount - spent, Decimal('0.00')),
        'completion': completion,
        'spent_percent': min(
            round(spent / budget.amount * 100) if budget.amount else 0,
            100,
        ),
        'planned_percent': min(
            round(total / budget.amount * 100) if budget.amount else 0,
            100,
        ),
        'category_data': category_data,
        'suggestions': suggestions,
        'item_form': ShoppingItemForm(),
        'budget_form': ShoppingBudgetForm(instance=budget),
    }


def _list_context(request, item_form=None, dialog_open=False, active_item=None):
    context = _page_context(request.user, 'shopping_list')
    status = request.GET.get('status', 'all')
    if status not in {'all', 'pending', 'purchased'}:
        status = 'all'

    items = ShoppingItem.objects.filter(user=request.user).select_related(
        'category'
    )
    if status == 'pending':
        items = items.filter(purchased=False)
    elif status == 'purchased':
        items = items.filter(purchased=True)

    search = request.GET.get('q', '').strip()
    if search:
        items = items.filter(name__icontains=search)

    category_slug = request.GET.get('category', '')
    if category_slug:
        items = items.filter(category__slug=category_slug)

    context.update({
        'items': items,
        'status_filter': status,
        'search_query': search,
        'category_filter': category_slug,
        'visible_count': items.count(),
        'used_category_count': ShoppingItem.objects.filter(
            user=request.user
        ).values('category').distinct().count(),
        'item_form': item_form or ShoppingItemForm(),
        'item_dialog_open': dialog_open,
        'active_item': active_item,
    })
    return context


@login_required
def dashboard(request):
    local_hour = timezone.localtime(timezone.now()).hour
    if 5 <= local_hour < 12:
        greeting = 'Good morning'
    elif 12 <= local_hour < 17:
        greeting = 'Good afternoon'
    elif 17 <= local_hour < 21:
        greeting = 'Good evening'
    else:
        greeting = 'Good night'

    context = _page_context(request.user, 'dashboard')
    context['greeting'] = greeting
    available_products = Product.objects.filter(
        available=True,
    ).select_related('category')
    context['dashboard_categories'] = []
    for category in ShoppingCategory.objects.filter(
        slug__in=CATALOG_CATEGORY_SLUGS,
    ):
        category_product = available_products.filter(
            category=category,
        ).first()
        if category_product:
            context['dashboard_categories'].append({
                'category': category,
                'product': category_product,
            })

    deals = list(available_products.order_by('price', 'name')[:4])
    deal_ids = [product.pk for product in deals]
    context['daily_deals'] = deals
    recommendations = list(available_products.exclude(
        pk__in=deal_ids,
    ).order_by('category__name', 'name')[:3])
    if len(recommendations) < 3:
        recommendation_ids = [product.pk for product in recommendations]
        missing_count = 3 - len(recommendations)
        recommendations.extend(
            available_products.exclude(
                pk__in=recommendation_ids,
            ).order_by('category__name', 'name')[:missing_count]
        )
    context['recommended_products'] = recommendations
    context['hero_product'] = available_products.order_by(
        'category__name',
        'name',
    ).first()
    return render(request, 'shopping/dashboard.html', context)


@login_required
def shopping_list(request):
    return render(request, 'shopping/shopping_list.html', _list_context(request))


@login_required
def insights(request):
    return render(
        request,
        'shopping/insights.html',
        _page_context(request.user, 'insights'),
    )


@login_required
def store(request):
    context = _page_context(request.user, 'store')
    categories = list(
        ShoppingCategory.objects.filter(slug__in=CATALOG_CATEGORY_SLUGS)
    )
    categories.sort(key=lambda category: CATALOG_CATEGORY_SLUGS.index(category.slug))
    products = Product.objects.select_related('category')
    search = request.GET.get('q', '').strip()[:100]
    category_slug = request.GET.get('category', '')

    if search:
        products = products.filter(
            Q(name__icontains=search)
            | Q(category__name__icontains=search)
        )
    if category_slug in CATALOG_CATEGORY_SLUGS:
        products = products.filter(category__slug=category_slug)
    else:
        category_slug = ''

    context.update({
        'categories': categories,
        'products': products.distinct(),
        'search_query': search,
        'category_filter': category_slug,
        'product_count': products.count(),
    })
    return render(request, 'shopping/store.html', context)


@login_required
def cart(request):
    context = _page_context(request.user, 'cart')
    cart = _get_cart(request.user)
    items = list(
        CartItem.objects.filter(cart=cart).select_related(
            'product',
            'product__category',
        )
    )
    context.update({
        'cart_items': items,
        'cart_quantity': sum(item.quantity for item in items),
        'cart_subtotal': sum(
            (item.total_price for item in items),
            Decimal('0.00'),
        ),
    })
    return render(request, 'shopping/cart.html', context)


@require_POST
@login_required
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    form = CartAddForm(request.POST)
    if not product.available:
        messages.error(request, f'{product.name} is currently unavailable.')
        return redirect(_return_view(request))
    if not form.is_valid():
        messages.error(request, 'Choose a valid quantity between 1 and 999.')
        return redirect(_return_view(request))

    cart = _get_cart(request.user)
    quantity = form.cleaned_data['quantity']
    with transaction.atomic():
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity},
        )
        if not created:
            if item.quantity + quantity > 999:
                messages.error(request, 'A cart item cannot exceed 999 units.')
                return redirect(_return_view(request))
            item.quantity += quantity
            item.save(update_fields=('quantity', 'updated_at'))

    messages.success(request, f'{product.name} added to your cart.')
    return redirect(_return_view(request))


@require_POST
@login_required
def cart_item_adjust(request, item_id):
    item = get_object_or_404(
        CartItem,
        pk=item_id,
        cart=_get_cart(request.user),
    )
    form = CartChangeForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Choose a valid quantity adjustment.')
        return redirect('shopping:cart')

    change = int(form.cleaned_data['change'])
    next_quantity = item.quantity + change
    if next_quantity < 1:
        messages.info(request, 'Cart quantity cannot be less than one.')
    elif next_quantity > 999:
        messages.error(request, 'A cart item cannot exceed 999 units.')
    else:
        item.quantity = next_quantity
        item.save(update_fields=('quantity', 'updated_at'))
        messages.success(request, f'{item.product.name} quantity updated.')
    return redirect('shopping:cart')


@require_POST
@login_required
def cart_item_remove(request, item_id):
    item = get_object_or_404(
        CartItem,
        pk=item_id,
        cart=_get_cart(request.user),
    )
    name = item.product.name
    item.delete()
    messages.success(request, f'{name} removed from your cart.')
    return redirect('shopping:cart')


@require_POST
@login_required
def cart_item_to_list(request, item_id):
    with transaction.atomic():
        cart_item = get_object_or_404(
            CartItem.objects.select_related('product', 'product__category'),
            pk=item_id,
            cart=_get_cart(request.user),
        )
        product = cart_item.product
        if not product.available:
            messages.error(request, f'{product.name} is currently unavailable.')
            return redirect('shopping:cart')

        list_item = ShoppingItem.objects.filter(
            user=request.user,
            name__iexact=product.name,
            category=product.category,
        ).first()
        if list_item:
            if list_item.quantity + cart_item.quantity > 999:
                messages.error(
                    request,
                    f'{product.name} would exceed the 999 item quantity limit.',
                )
                return redirect('shopping:cart')
            list_item.quantity += cart_item.quantity
            list_item.price = product.price
            list_item.purchased = False
            list_item.save(
                update_fields=('quantity', 'price', 'purchased', 'updated_at')
            )
        else:
            ShoppingItem.objects.create(
                user=request.user,
                name=product.name,
                quantity=cart_item.quantity,
                category=product.category,
                price=product.price,
            )
        cart_item.delete()

    messages.success(request, f'{product.name} added to your shopping list.')
    return redirect('shopping:cart')


@require_POST
@login_required
def item_create(request):
    form = ShoppingItemForm(request.POST)
    if form.is_valid():
        item = form.save_for_user(request.user)
        messages.success(request, f'{item.name} added to your list.')
        return redirect('shopping:shopping_list')

    messages.error(request, 'Please correct the item details below.')
    return render(
        request,
        'shopping/shopping_list.html',
        _list_context(request, item_form=form, dialog_open=True),
        status=422,
    )


@require_POST
@login_required
def item_update(request, item_id):
    item = get_object_or_404(ShoppingItem, pk=item_id, user=request.user)
    form = ShoppingItemForm(request.POST, instance=item)
    if form.is_valid():
        item = form.save_for_user(request.user)
        messages.success(request, f'{item.name} updated.')
        return redirect('shopping:shopping_list')

    messages.error(request, 'Please correct the item details below.')
    return render(
        request,
        'shopping/shopping_list.html',
        _list_context(
            request,
            item_form=form,
            dialog_open=True,
            active_item=item,
        ),
        status=422,
    )


@require_POST
@login_required
def item_toggle(request, item_id):
    item = get_object_or_404(ShoppingItem, pk=item_id, user=request.user)
    item.purchased = not item.purchased
    item.save(update_fields=('purchased', 'updated_at'))
    message = (
        f'{item.name} marked as purchased.'
        if item.purchased
        else f'{item.name} moved back to your list.'
    )
    messages.success(request, message)
    return redirect(_return_view(request))


@require_POST
@login_required
def item_delete(request, item_id):
    item = get_object_or_404(ShoppingItem, pk=item_id, user=request.user)
    name = item.name
    item.delete()
    messages.success(request, f'{name} removed from your list.')
    return redirect(_return_view(request))


@require_POST
@login_required
def budget_update(request):
    budget = _get_budget(request.user)
    form = ShoppingBudgetForm(request.POST, instance=budget)
    if form.is_valid():
        form.save()
        messages.success(request, 'Shopping budget updated.')
    else:
        errors = ' '.join(
            error
            for field_errors in form.errors.values()
            for error in field_errors
        )
        messages.error(request, errors or 'Enter a valid shopping budget.')
    return redirect(_return_view(request))


@require_POST
@login_required
def suggestion_add(request):
    suggestion = SUGGESTIONS.get(request.POST.get('suggestion', ''))
    if not suggestion:
        messages.error(request, 'That shopping suggestion is not available.')
        return redirect('shopping:dashboard')

    if ShoppingItem.objects.filter(
        user=request.user,
        name__iexact=suggestion['name'],
    ).exists():
        messages.info(request, f"{suggestion['name']} is already on your list.")
        return redirect('shopping:dashboard')

    category = get_object_or_404(
        ShoppingCategory,
        slug=suggestion['category'],
    )
    ShoppingItem.objects.create(
        user=request.user,
        name=suggestion['name'],
        quantity=1,
        category=category,
        price=suggestion['price'],
    )
    messages.success(request, f"{suggestion['name']} added to your list.")
    return redirect('shopping:dashboard')


def _return_view(request):
    view_name = RETURN_VIEWS.get(
        request.POST.get('return_to', ''),
        'shopping:dashboard',
    )
    return view_name
