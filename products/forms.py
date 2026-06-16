from django import forms
from django.core.exceptions import ValidationError
from .models import Product, Category, Supplier, Review


class CategoryForm(forms.ModelForm):
    """Form for creating and updating categories"""
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category description',
                'rows': 4
            }),
        }


class SupplierForm(forms.ModelForm):
    """Form for creating and updating suppliers"""
    class Meta:
        model = Supplier
        fields = ['name', 'email', 'phone', 'address', 'city', 'country']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter supplier name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'supplier@example.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 (555) 123-4567'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter supplier address',
                'rows': 3
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Country'
            }),
        }


class ProductForm(forms.ModelForm):
    """Form for creating and updating products"""
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'quantity', 'image', 'category', 'supplier']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product description',
                'rows': 4
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'min': '0'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'supplier': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def clean_price(self):
        """Validate price is positive"""
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise ValidationError('Price must be a positive number.')
        return price

    def clean_quantity(self):
        """Validate quantity is non-negative"""
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None and quantity < 0:
            raise ValidationError('Quantity cannot be negative.')
        return quantity


class ReviewForm(forms.ModelForm):
    """Form for creating and updating product reviews"""
    def __init__(self, *args, **kwargs):
        self.product = kwargs.pop('product', None)
        super().__init__(*args, **kwargs)

    class Meta:
        model = Review
        fields = ['author', 'email', 'rating', 'comment']
        widgets = {
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your.email@example.com'
            }),
            'rating': forms.RadioSelect(attrs={
                'class': 'form-check-input'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Share your review...',
                'rows': 5
            }),
        }

    def clean_email(self):
        """Validate email is unique per product"""
        email = self.cleaned_data.get('email')
        product = self.product or getattr(self.instance, 'product', None)
        
        if product and Review.objects.filter(product=product, email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('A review from this email already exists for this product.')
        return email
