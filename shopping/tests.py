from datetime import datetime, timezone as datetime_timezone
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import (
    CartItem,
    Product,
    ShoppingBudget,
    ShoppingCategory,
    ShoppingCart,
    ShoppingItem,
)


class AuthenticatedTestCase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='shopper',
            email='shopper@example.com',
            password='Secure-test-password-42',
            first_name='Asha',
        )
        self.client.force_login(self.user)


class AuthenticationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username='shopper',
            email='shopper@example.com',
            password='Secure-test-password-42',
            first_name='Asha',
        )

    def test_login_page_uses_store_products_and_has_no_password_reset_link(self):
        response = self.client.get(reverse('shopping:login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/login.html')
        self.assertContains(response, 'Welcome Back')
        self.assertContains(response, 'Email or username')
        self.assertContains(response, 'Keep me signed in')
        self.assertContains(response, 'private to your account')
        self.assertNotContains(response, 'Forgot password')
        self.assertNotContains(response, 'shared across this workspace')
        self.assertNotContains(response, 'autofocus')
        self.assertContains(response, 'product-fallback.svg')

    def test_successful_login_with_username_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('shopping:login'),
            {
                'username': 'shopper',
                'password': 'Secure-test-password-42',
            },
        )

        self.assertRedirects(response, reverse('shopping:dashboard'))
        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            self.user.pk,
        )
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_successful_login_with_email_and_remember_option(self):
        response = self.client.post(
            reverse('shopping:login'),
            {
                'username': 'SHOPPER@example.com',
                'password': 'Secure-test-password-42',
                'remember_me': 'on',
            },
        )

        self.assertRedirects(response, reverse('shopping:dashboard'))
        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            self.user.pk,
        )
        self.assertFalse(self.client.session.get_expire_at_browser_close())
        self.assertLessEqual(
            self.client.session.get_expiry_age(),
            settings.SESSION_COOKIE_AGE,
        )

    def test_email_login_is_rejected_when_email_is_not_unique(self):
        get_user_model().objects.create_user(
            username='another-shopper',
            email='shopper@example.com',
            password='Different-password-42',
        )

        response = self.client.post(
            reverse('shopping:login'),
            {
                'username': 'shopper@example.com',
                'password': 'Secure-test-password-42',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'That email/username and password combination did not match.',
        )
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_credentials_show_friendly_error(self):
        response = self.client.post(
            reverse('shopping:login'),
            {
                'username': 'shopper',
                'password': 'incorrect-password',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'That email/username and password combination did not match.',
        )
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_protected_route_redirects_to_login_and_returns_after_authentication(self):
        store_url = reverse('shopping:store')
        response = self.client.get(store_url)

        self.assertRedirects(
            response,
            f'{reverse("shopping:login")}?next={store_url}',
        )

        response = self.client.post(
            reverse('shopping:login'),
            {
                'username': 'shopper',
                'password': 'Secure-test-password-42',
                'next': store_url,
            },
        )
        self.assertRedirects(response, store_url)

    def test_authenticated_user_is_redirected_away_from_login(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('shopping:login'))

        self.assertRedirects(response, reverse('shopping:dashboard'))

    def test_logout_requires_post_and_ends_the_session(self):
        self.client.force_login(self.user)
        self.assertEqual(
            self.client.get(reverse('shopping:logout')).status_code,
            405,
        )

        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        self.assertEqual(
            csrf_client.post(reverse('shopping:logout')).status_code,
            403,
        )

        response = self.client.post(reverse('shopping:logout'))

        self.assertRedirects(response, reverse('shopping:login'))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertRedirects(
            self.client.get(reverse('shopping:dashboard')),
            f'{reverse("shopping:login")}?next={reverse("shopping:dashboard")}',
        )

    def test_login_post_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse('shopping:login'),
            {
                'username': 'shopper',
                'password': 'Secure-test-password-42',
            },
        )

        self.assertEqual(response.status_code, 403)


class ShoppingPageTests(AuthenticatedTestCase):
    def test_dashboard_list_and_insights_routes_render(self):
        routes = (
            reverse('shopping:dashboard'),
            reverse('shopping:shopping_list'),
            reverse('shopping:insights'),
        )
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'SmartCart')

    def test_store_and_cart_routes_render(self):
        for route in (
            reverse('shopping:store'),
            reverse('shopping:cart'),
        ):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Shopping cart')

    def test_shopping_list_can_search_and_filter(self):
        category = ShoppingCategory.objects.get(slug='groceries')
        ShoppingItem.objects.create(
            user=self.user,
            name='Whole bean coffee',
            quantity=1,
            category=category,
            price=Decimal('14.99'),
        )
        response = self.client.get(
            reverse('shopping:shopping_list'),
            {'q': 'coffee', 'status': 'pending'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Whole bean coffee')
        self.assertNotContains(response, 'Oat milk')


class DashboardGreetingTests(AuthenticatedTestCase):
    @override_settings(TIME_ZONE='Asia/Kolkata')
    def test_dashboard_greeting_uses_current_indian_local_time(self):
        cases = (
            (datetime(2025, 12, 31, 23, 29, tzinfo=datetime_timezone.utc), 'Good night'),
            (datetime(2025, 12, 31, 23, 30, tzinfo=datetime_timezone.utc), 'Good morning'),
            (datetime(2026, 1, 1, 6, 29, tzinfo=datetime_timezone.utc), 'Good morning'),
            (datetime(2026, 1, 1, 6, 30, tzinfo=datetime_timezone.utc), 'Good afternoon'),
            (datetime(2026, 1, 1, 11, 29, tzinfo=datetime_timezone.utc), 'Good afternoon'),
            (datetime(2026, 1, 1, 11, 30, tzinfo=datetime_timezone.utc), 'Good evening'),
            (datetime(2026, 1, 1, 15, 29, tzinfo=datetime_timezone.utc), 'Good evening'),
            (datetime(2026, 1, 1, 15, 30, tzinfo=datetime_timezone.utc), 'Good night'),
        )

        for utc_now, greeting in cases:
            with self.subTest(utc_now=utc_now, greeting=greeting):
                with patch('shopping.views.timezone.now', return_value=utc_now):
                    response = self.client.get(reverse('shopping:dashboard'))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f'{greeting}, Asha')


class DashboardStorefrontTests(AuthenticatedTestCase):
    @classmethod
    def setUpTestData(cls):
        groceries = ShoppingCategory.objects.get(slug='groceries')
        fruits = ShoppingCategory.objects.get(slug='fruits')
        cls.products = [
            Product.objects.create(
                category=groceries if index % 2 == 0 else fruits,
                name=f'Dashboard sample {index}',
                slug=f'dashboard-sample-{index}',
                price=Decimal(f'{index * 10}.00'),
                unit='1 pack',
                image='https://images.unsplash.com/photo-1542838132-92c53300491e',
                available=index != 7,
            )
            for index in range(1, 8)
        ]

    def test_dashboard_shows_store_sections_and_available_catalog_products(self):
        response = self.client.get(reverse('shopping:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Shop by category')
        self.assertContains(response, 'Daily deals')
        self.assertContains(response, 'Recommended for you')
        self.assertContains(response, 'Search fresh groceries')
        self.assertContains(response, 'Dashboard sample 1')
        self.assertNotContains(response, 'Dashboard sample 7')
        self.assertEqual(len(response.context['daily_deals']), 4)
        self.assertEqual(len(response.context['recommended_products']), 3)

    def test_dashboard_shopping_summary_is_in_sidebar_before_storefront(self):
        response = self.client.get(reverse('shopping:dashboard'))
        html = response.content.decode()

        self.assertLess(
            html.index('dashboard-sidebar-plan'),
            html.index('market-header'),
        )
        for label in (
            'List estimate',
            'Purchased progress',
            'Still to buy',
            'Budget remaining',
            'Add list item',
            'My list',
            'Insights',
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)

    def test_dashboard_add_to_cart_uses_current_users_cart(self):
        product = self.products[0]

        response = self.client.post(
            reverse('shopping:cart_add', args=(product.pk,)),
            {'quantity': '2', 'return_to': 'dashboard'},
        )

        self.assertRedirects(response, reverse('shopping:dashboard'))
        self.assertEqual(
            CartItem.objects.get(
                cart__user=self.user,
                product=product,
            ).quantity,
            2,
        )
        self.assertEqual(
            self.client.get(reverse('shopping:dashboard')).context['cart_count'],
            2,
        )


class ShoppingItemActionTests(AuthenticatedTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = ShoppingCategory.objects.get(slug='groceries')

    def _item_data(self, **overrides):
        return {
            'name': 'Test apples',
            'quantity': '2',
            'category': str(self.category.pk),
            'price': '3.25',
            **overrides,
        }

    def test_create_update_toggle_and_delete_item(self):
        response = self.client.post(
            reverse('shopping:item_create'),
            self._item_data(),
        )
        self.assertRedirects(response, reverse('shopping:shopping_list'))
        item = ShoppingItem.objects.get(name='Test apples')

        response = self.client.post(
            reverse('shopping:item_update', args=(item.pk,)),
            self._item_data(name='Green apples', price='4.00'),
        )
        self.assertRedirects(response, reverse('shopping:shopping_list'))
        item.refresh_from_db()
        self.assertEqual(item.name, 'Green apples')
        self.assertEqual(item.price, Decimal('4.00'))

        response = self.client.post(
            reverse('shopping:item_toggle', args=(item.pk,)),
            {'return_to': 'shopping_list'},
        )
        self.assertRedirects(response, reverse('shopping:shopping_list'))
        item.refresh_from_db()
        self.assertTrue(item.purchased)

        response = self.client.post(
            reverse('shopping:item_delete', args=(item.pk,)),
            {'return_to': 'shopping_list'},
        )
        self.assertRedirects(response, reverse('shopping:shopping_list'))
        self.assertFalse(ShoppingItem.objects.filter(pk=item.pk).exists())

    def test_invalid_item_is_not_saved(self):
        response = self.client.post(
            reverse('shopping:item_create'),
            self._item_data(quantity='0'),
        )
        self.assertEqual(response.status_code, 422)
        self.assertFalse(ShoppingItem.objects.filter(name='Test apples').exists())

    def test_item_actions_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse('shopping:item_create'),
            self._item_data(),
        )
        self.assertEqual(response.status_code, 403)


class ShoppingBudgetTests(AuthenticatedTestCase):
    def test_budget_can_be_updated_and_invalid_amount_is_rejected(self):
        budget = ShoppingBudget.objects.create(
            user=self.user,
            name='Monthly plan',
            amount=Decimal('240.00'),
        )
        response = self.client.post(
            reverse('shopping:budget_update'),
            {'amount': '315.75', 'return_to': 'insights'},
        )
        self.assertRedirects(response, reverse('shopping:insights'))
        budget.refresh_from_db()
        self.assertEqual(budget.amount, Decimal('315.75'))

        response = self.client.post(
            reverse('shopping:budget_update'),
            {'amount': '0', 'return_to': 'dashboard'},
        )
        self.assertRedirects(response, reverse('shopping:dashboard'))
        budget.refresh_from_db()
        self.assertEqual(budget.amount, Decimal('315.75'))


class ShoppingSuggestionTests(AuthenticatedTestCase):
    def test_suggestion_adds_once_and_rejects_duplicate(self):
        response = self.client.post(
            reverse('shopping:suggestion_add'),
            {'suggestion': 'bananas'},
        )
        self.assertRedirects(response, reverse('shopping:dashboard'))
        item = ShoppingItem.objects.get(name='Bananas')
        self.assertEqual(item.user, self.user)
        self.assertEqual(item.category.slug, 'fruits')

        self.client.post(
            reverse('shopping:suggestion_add'),
            {'suggestion': 'bananas'},
        )
        self.assertEqual(
            ShoppingItem.objects.filter(
                user=self.user,
                name='Bananas',
            ).count(),
            1,
        )


class ProductCatalogTests(AuthenticatedTestCase):
    def test_seed_command_is_repeatable_and_creates_at_least_30_products(self):
        output = StringIO()
        call_command('seed_products', stdout=output)
        first_count = Product.objects.count()
        call_command('seed_products', stdout=output)

        self.assertGreaterEqual(first_count, 30)
        self.assertEqual(Product.objects.count(), first_count)
        self.assertEqual(
            Product.objects.values('slug').distinct().count(),
            first_count,
        )
        self.assertEqual(
            ShoppingCategory.objects.filter(
                slug__in=(
                    'fruits',
                    'vegetables',
                    'groceries',
                    'dairy-products',
                    'snacks-and-beverages',
                    'personal-care',
                    'household-essentials',
                )
            ).count(),
            7,
        )

    def test_money_filter_formats_indian_grouping_and_negative_values(self):
        from .templatetags.shopping_format import money

        self.assertEqual(money(Decimal('1234567.89')), '₹12,34,567.89')
        self.assertEqual(money(Decimal('-12000.00')), '-₹12,000.00')


class CartFlowTests(AuthenticatedTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = ShoppingCategory.objects.get(slug='groceries')
        cls.product = Product.objects.create(
            category=cls.category,
            name='Test Basmati Rice',
            slug='test-basmati-rice',
            price=Decimal('179.00'),
            unit='1 kg',
            image='https://images.unsplash.com/photo-1586201375761-83865001e31c',
        )

    def _cart_add(self, quantity='1'):
        return self.client.post(
            reverse('shopping:cart_add', args=(self.product.pk,)),
            {'quantity': quantity, 'return_to': 'store'},
        )

    def test_repeated_additions_increment_one_cart_row(self):
        self._cart_add('2')
        response = self._cart_add('3')

        self.assertRedirects(response, reverse('shopping:store'))
        cart = ShoppingCart.objects.get(user=self.user)
        self.assertEqual(CartItem.objects.filter(cart=cart).count(), 1)
        self.assertEqual(CartItem.objects.get(cart=cart).quantity, 5)
        self.assertContains(self.client.get(reverse('shopping:store')), '>5<')
        cart_response = self.client.get(reverse('shopping:cart'))
        self.assertEqual(cart_response.context['cart_quantity'], 5)
        self.assertEqual(
            cart_response.context['cart_subtotal'],
            self.product.price * 5,
        )

    def test_cart_quantity_adjustment_and_remove(self):
        self._cart_add('2')
        item = CartItem.objects.get(cart__user=self.user)
        self.client.post(
            reverse('shopping:cart_item_adjust', args=(item.pk,)),
            {'change': '-1'},
        )
        item.refresh_from_db()
        self.assertEqual(item.quantity, 1)

        self.client.post(
            reverse('shopping:cart_item_adjust', args=(item.pk,)),
            {'change': '1'},
        )
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)

        self.client.post(reverse('shopping:cart_item_remove', args=(item.pk,)))
        self.assertFalse(CartItem.objects.filter(cart__user=self.user).exists())

    def test_cart_product_transfers_to_shopping_list_and_updates_budget_totals(self):
        starting_total = sum(
            (
                item.total_price
                for item in ShoppingItem.objects.filter(user=self.user)
            ),
            Decimal('0.00'),
        )
        self._cart_add('2')
        cart_item = CartItem.objects.get(cart__user=self.user)

        response = self.client.post(
            reverse('shopping:cart_item_to_list', args=(cart_item.pk,))
        )

        self.assertRedirects(response, reverse('shopping:cart'))
        list_item = ShoppingItem.objects.get(
            user=self.user,
            name=self.product.name,
        )
        self.assertEqual(list_item.quantity, 2)
        self.assertEqual(list_item.price, self.product.price)
        self.assertEqual(list_item.category, self.product.category)
        self.assertFalse(CartItem.objects.filter(cart__user=self.user).exists())
        dashboard_response = self.client.get(reverse('shopping:dashboard'))
        self.assertEqual(
            dashboard_response.context['total'],
            starting_total + list_item.total_price,
        )
        self.assertEqual(
            dashboard_response.context['remaining_budget'],
            (
                dashboard_response.context['budget'].amount
                - starting_total
                - list_item.total_price
            ),
        )
        grocery_amount = next(
            entry['amount']
            for entry in dashboard_response.context['category_data']
            if entry['category'] == self.category
        )
        self.assertGreaterEqual(grocery_amount, list_item.total_price)

    def test_transfer_merges_with_existing_shopping_list_item(self):
        existing = ShoppingItem.objects.create(
            user=self.user,
            name=self.product.name.lower(),
            quantity=1,
            category=self.category,
            price=Decimal('150.00'),
            purchased=True,
        )
        self._cart_add('2')
        cart_item = CartItem.objects.get(cart__user=self.user)

        self.client.post(
            reverse('shopping:cart_item_to_list', args=(cart_item.pk,))
        )

        existing.refresh_from_db()
        self.assertEqual(
            ShoppingItem.objects.filter(
                user=self.user,
                name__iexact=self.product.name,
                category=self.category,
            ).count(),
            1,
        )
        self.assertEqual(existing.quantity, 3)
        self.assertEqual(existing.price, self.product.price)
        self.assertFalse(existing.purchased)

    def test_unavailable_products_cannot_be_added_to_cart(self):
        self.product.available = False
        self.product.save(update_fields=('available',))

        self._cart_add()

        self.assertFalse(CartItem.objects.filter(cart__user=self.user).exists())

    def test_cart_actions_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse('shopping:cart_add', args=(self.product.pk,)),
            {'quantity': '1'},
        )
        self.assertEqual(response.status_code, 403)


class MultiUserIsolationTests(AuthenticatedTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = ShoppingCategory.objects.get(slug='groceries')
        cls.product = Product.objects.create(
            category=cls.category,
            name='Shared Catalog Rice',
            slug='shared-catalog-rice',
            price=Decimal('199.00'),
            unit='1 kg',
            image='https://images.unsplash.com/photo-1586201375761-83865001e31c',
        )

    def setUp(self):
        super().setUp()
        self.other_user = get_user_model().objects.create_user(
            username='another-shopper',
            email='another@example.com',
            password='Another-secure-password-42',
            first_name='Mina',
        )
        self.other_client = Client()
        self.other_client.force_login(self.other_user)

    def test_user_cannot_see_another_users_shopping_list(self):
        private_item = ShoppingItem.objects.create(
            user=self.other_user,
            name='Mina private saffron',
            quantity=1,
            category=self.category,
            price=Decimal('450.00'),
        )

        list_response = self.client.get(reverse('shopping:shopping_list'))
        dashboard_response = self.client.get(reverse('shopping:dashboard'))
        insights_response = self.client.get(reverse('shopping:insights'))

        self.assertNotContains(list_response, private_item.name)
        self.assertNotContains(dashboard_response, private_item.name)
        self.assertNotContains(insights_response, private_item.name)
        self.assertEqual(list_response.context['item_count'], 0)
        self.assertEqual(dashboard_response.context['total'], Decimal('0.00'))

    def test_user_cannot_see_or_change_another_users_cart(self):
        other_cart = ShoppingCart.objects.create(user=self.other_user)
        other_cart_item = CartItem.objects.create(
            cart=other_cart,
            product=self.product,
            quantity=3,
        )

        user_a_response = self.client.get(reverse('shopping:cart'))
        user_b_response = self.other_client.get(reverse('shopping:cart'))

        self.assertNotContains(user_a_response, self.product.name)
        self.assertContains(user_b_response, self.product.name)
        self.assertEqual(user_a_response.context['cart_quantity'], 0)
        self.assertEqual(user_b_response.context['cart_quantity'], 3)

        for action in (
            'cart_item_adjust',
            'cart_item_remove',
            'cart_item_to_list',
        ):
            with self.subTest(action=action):
                response = self.client.post(
                    reverse(
                        f'shopping:{action}',
                        args=(other_cart_item.pk,),
                    ),
                    {'change': '-1'},
                )
                self.assertEqual(response.status_code, 404)

        other_cart_item.refresh_from_db()
        self.assertEqual(other_cart_item.quantity, 3)
        self.assertFalse(
            ShoppingItem.objects.filter(
                user=self.user,
                name=self.product.name,
            ).exists()
        )

    def test_user_cannot_change_another_users_budget(self):
        other_budget = ShoppingBudget.objects.create(
            user=self.other_user,
            name='Mina plan',
            amount=Decimal('950.00'),
        )

        response = self.client.post(
            reverse('shopping:budget_update'),
            {'amount': '125.00'},
        )

        self.assertRedirects(response, reverse('shopping:dashboard'))
        other_budget.refresh_from_db()
        self.assertEqual(other_budget.amount, Decimal('950.00'))
        self.assertEqual(
            ShoppingBudget.objects.get(user=self.user).amount,
            Decimal('125.00'),
        )
        user_a_dashboard = self.client.get(reverse('shopping:dashboard'))
        user_b_dashboard = self.other_client.get(reverse('shopping:dashboard'))
        self.assertEqual(
            user_a_dashboard.context['budget'].amount,
            Decimal('125.00'),
        )
        self.assertEqual(
            user_b_dashboard.context['budget'].amount,
            Decimal('950.00'),
        )

    def test_user_cannot_modify_or_delete_another_users_item(self):
        other_item = ShoppingItem.objects.create(
            user=self.other_user,
            name='Mina private lentils',
            quantity=2,
            category=self.category,
            price=Decimal('110.00'),
        )
        item_data = {
            'name': 'Changed lentils',
            'quantity': '1',
            'category': str(self.category.pk),
            'price': '10.00',
        }

        update_response = self.client.post(
            reverse('shopping:item_update', args=(other_item.pk,)),
            item_data,
        )
        toggle_response = self.client.post(
            reverse('shopping:item_toggle', args=(other_item.pk,)),
        )
        delete_response = self.client.post(
            reverse('shopping:item_delete', args=(other_item.pk,)),
        )

        self.assertEqual(update_response.status_code, 404)
        self.assertEqual(toggle_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        other_item.refresh_from_db()
        self.assertEqual(other_item.name, 'Mina private lentils')
        self.assertEqual(other_item.quantity, 2)
        self.assertFalse(other_item.purchased)

    def test_cart_transfer_only_updates_the_owning_users_list(self):
        other_cart = ShoppingCart.objects.create(user=self.other_user)
        other_cart_item = CartItem.objects.create(
            cart=other_cart,
            product=self.product,
            quantity=2,
        )

        response = self.client.post(
            reverse(
                'shopping:cart_item_to_list',
                args=(other_cart_item.pk,),
            )
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(
            ShoppingItem.objects.filter(
                user=self.user,
                name=self.product.name,
            ).exists()
        )
        self.assertTrue(
            CartItem.objects.filter(
                pk=other_cart_item.pk,
                cart__user=self.other_user,
            ).exists()
        )

        response = self.other_client.post(
            reverse(
                'shopping:cart_item_to_list',
                args=(other_cart_item.pk,),
            )
        )

        self.assertRedirects(response, reverse('shopping:cart'))
        self.assertTrue(
            ShoppingItem.objects.filter(
                user=self.other_user,
                name=self.product.name,
                quantity=2,
            ).exists()
        )
        self.assertFalse(
            ShoppingItem.objects.filter(
                user=self.user,
                name=self.product.name,
            ).exists()
        )

    def test_product_catalog_is_global_but_carts_are_independent(self):
        for client in (self.client, self.other_client):
            with self.subTest(user=client.session.get('_auth_user_id')):
                response = client.get(reverse('shopping:store'))
                self.assertContains(response, self.product.name)
                response = client.post(
                    reverse('shopping:cart_add', args=(self.product.pk,)),
                    {'quantity': '1', 'return_to': 'store'},
                )
                self.assertRedirects(response, reverse('shopping:store'))

        self.assertEqual(
            Product.objects.filter(slug=self.product.slug).count(),
            1,
        )
        self.assertEqual(
            ShoppingCart.objects.filter(
                user__in=(self.user, self.other_user)
            ).count(),
            2,
        )
        self.assertEqual(
            CartItem.objects.filter(
                cart__user__in=(self.user, self.other_user),
                product=self.product,
            ).count(),
            2,
        )
        self.assertEqual(
            CartItem.objects.get(
                cart__user=self.user,
                product=self.product,
            ).quantity,
            1,
        )
        self.assertEqual(
            CartItem.objects.get(
                cart__user=self.other_user,
                product=self.product,
            ).quantity,
            1,
        )
