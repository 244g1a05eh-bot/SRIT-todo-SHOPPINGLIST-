from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from .models import ShoppingBudget, ShoppingItem


class SmartCartAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': (
            'That email/username and password combination did not match. '
            'Please try again.'
        ),
    }

    remember_me = forms.BooleanField(
        required=False,
        label='Keep me signed in',
    )

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields['username'].label = 'Email or username'
        self.fields['username'].widget.attrs.update({
            'autocomplete': 'username',
            'placeholder': 'you@example.com',
            'class': 'auth-input',
        })
        self.fields['username'].widget.attrs.pop('autofocus', None)
        self.fields['password'].widget.attrs.update({
            'autocomplete': 'current-password',
            'placeholder': 'Enter your password',
            'class': 'auth-input',
        })
        self.fields['remember_me'].widget.attrs['class'] = 'auth-checkbox'

    def clean(self):
        identifier = self.cleaned_data.get('username', '').strip()
        self.cleaned_data['username'] = identifier

        if identifier and '@' in identifier:
            user_model = get_user_model()
            usernames = list(
                user_model._default_manager.filter(
                    email__iexact=identifier,
                ).values_list(user_model.USERNAME_FIELD, flat=True)[:2]
            )
            if len(usernames) > 1:
                raise ValidationError(
                    self.error_messages['invalid_login'],
                    code='invalid_login',
                    params={'username': self.username_field.verbose_name},
                )
            if usernames:
                self.cleaned_data['username'] = usernames[0]

        return super().clean()


class ShoppingItemForm(forms.ModelForm):
    class Meta:
        model = ShoppingItem
        fields = ('name', 'quantity', 'category', 'price')
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'e.g. Almond butter',
                'maxlength': 70,
                'autocomplete': 'off',
            }),
            'quantity': forms.NumberInput(attrs={
                'min': 1,
                'max': 999,
                'step': 1,
            }),
            'category': forms.Select(),
            'price': forms.NumberInput(attrs={
                'min': 0,
                'max': 100000,
                'step': '0.01',
                'placeholder': '0.00',
            }),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name:
            raise forms.ValidationError('Enter a product name.')
        return name

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        if quantity > 999:
            raise forms.ValidationError('Quantity cannot exceed 999.')
        return quantity

    def clean_price(self):
        price = self.cleaned_data['price']
        if price > 100_000:
            raise forms.ValidationError('Price cannot exceed ₹1,00,000 per item.')
        return price

    def save_for_user(self, user):
        item = super().save(commit=False)
        item.user = user
        item.save()
        self.save_m2m()
        return item


class ShoppingBudgetForm(forms.ModelForm):
    class Meta:
        model = ShoppingBudget
        fields = ('amount',)
        widgets = {
            'amount': forms.NumberInput(attrs={
                'min': '0.01',
                'max': '1000000',
                'step': '0.01',
                'inputmode': 'decimal',
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount > 1_000_000:
            raise forms.ValidationError('Budget cannot exceed ₹10,00,000.')
        return amount


class CartAddForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        max_value=999,
        initial=1,
        widget=forms.NumberInput(attrs={
            'min': 1,
            'max': 999,
            'step': 1,
            'aria-label': 'Quantity',
        }),
    )


class CartChangeForm(forms.Form):
    change = forms.ChoiceField(choices=(('-1', 'Decrease'), ('1', 'Increase')))
