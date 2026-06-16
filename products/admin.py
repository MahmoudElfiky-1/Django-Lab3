from django.contrib import admin

from .models import Product, Category, Supplier, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin interface for Category model"""
    list_display = ('name', 'product_count', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Category Information', {
            'fields': ('name', 'description')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def product_count(self, obj):
        """Display number of products in category"""
        return obj.products.count()
    product_count.short_description = 'Products'


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    """Admin interface for Supplier model"""
    list_display = ('name', 'email', 'city', 'product_count', 'created_at')
    search_fields = ('name', 'email', 'city', 'country')
    list_filter = ('city', 'country', 'created_at')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Supplier Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Address', {
            'fields': ('address', 'city', 'country')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def product_count(self, obj):
        """Display number of products from supplier"""
        return obj.products.count()
    product_count.short_description = 'Products'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for Product model"""
    list_display = ('name', 'category', 'supplier', 'price', 'quantity', 'review_count', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('category', 'supplier', 'price', 'created_at')
    readonly_fields = ('created_at', 'updated_at', 'average_rating')
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'description', 'image')
        }),
        ('Pricing & Inventory', {
            'fields': ('price', 'quantity')
        }),
        ('Relationships', {
            'fields': ('category', 'supplier')
        }),
        ('Ratings', {
            'fields': ('average_rating',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def review_count(self, obj):
        """Display number of reviews"""
        return obj.reviews.count()
    review_count.short_description = 'Reviews'

    def average_rating(self, obj):
        """Display average rating"""
        rating = obj.get_average_rating()
        return f"{rating:.1f}" if rating else "No reviews"
    average_rating.short_description = 'Average Rating'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin interface for Review model"""
    list_display = ('author', 'product', 'rating', 'email', 'created_at')
    search_fields = ('author', 'email', 'product__name', 'comment')
    list_filter = ('rating', 'created_at', 'product')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Review Information', {
            'fields': ('product', 'author', 'email', 'rating')
        }),
        ('Comment', {
            'fields': ('comment',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
