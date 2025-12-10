from django.contrib import admin
from .models import Product, UserProfile, Order, OrderItem


class ProductAdmin(admin.ModelAdmin):
	list_display = ('name', 'category', 'price_display', 'stock')
	search_fields = ('name', 'description')
	list_filter = ('category',)

	def price_display(self, obj):
		if obj.price is None:
			return ""
		try:
			return f"Ksh {obj.price:,.2f}"
		except Exception:
			return obj.price
	price_display.short_description = 'Price'
	price_display.admin_order_field = 'price'


admin.site.register(Product, ProductAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ('user', 'role', 'farm_name', 'phone', 'location', 'preferred_payment_method')
	list_select_related = ('user',)
	list_filter = ('role', 'preferred_payment_method')


class OrderItemInline(admin.TabularInline):
	model = OrderItem
	extra = 0
	readonly_fields = ('product', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'status', 'payment_method', 'total', 'created', 'paid_at')
	list_filter = ('status', 'payment_method', 'created')
	search_fields = ('user__username', 'mpesa_receipt', 'customer_phone', 'delivery_location')
	readonly_fields = ('created', 'checkout_request_id', 'mpesa_receipt', 'paid_at')
	inlines = [OrderItemInline]
	
	def get_queryset(self, request):
		return super().get_queryset(request).select_related('user')
