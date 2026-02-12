from django.contrib import admin
from .models import Category, Product, Banner, Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    # Prevents changing item prices after they are bought
    readonly_fields = ('product', 'price', 'quantity') 

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # What you see in the main list
    list_display = ('id', 'user', 'status', 'tracking_number', 'expected_delivery', 'total_amount', 'created_at')
    
    # What you can filter by on the right sidebar
    list_filter = ('status', 'created_at', 'expected_delivery')
    
    # What you can search for in the search bar
    search_fields = ('id', 'full_name', 'phone', 'user__username')
    
    # Fields you can edit directly in the list view
    list_editable = ('status', 'tracking_number', 'expected_delivery')
    
    # Organizing the detail page into logical sections
    fieldsets = (
        ('Order Status', {
            'fields': ('status', 'tracking_number', 'expected_delivery')
        }),
        ('Delivery Details', {
            'fields': ('delivery_notes',),
        }),
        ('Customer & Payment Info', {
            'fields': ('user', 'full_name', 'phone', 'total_amount', 'payment_method'),
        }),
        ('Shipping Address', {
            'fields': ('address', 'city', 'pincode'),
        }),
    )
    
    # Making financial/user data read-only to prevent accidental changes
    readonly_fields = ('user', 'total_amount', 'payment_method', 'created_at')
    
    inlines = [OrderItemInline]

# Register other models
admin.site.register(Banner)
admin.site.register(Category)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock')
    list_filter = ('category',)
    search_fields = ('name',)