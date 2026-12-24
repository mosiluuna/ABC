from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Product, NewsletterSubscriber, ContactMessage, Register, Order, OrderItem


# 1
admin.site.register(Product)


# 2
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)


admin.site.register(NewsletterSubscriber, NewsletterSubscriberAdmin)


# 3
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'subject', 'message', 'create_at')
    search_fields = ('first_name', 'last_name', 'email', 'subject', 'message')


admin.site.register(ContactMessage, ContactMessageAdmin)

admin.site.unregister(User)
admin.site.register(User, BaseUserAdmin)


@admin.register(Register)
class RegisterAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'password', 'created_at')
    search_fields = ('user__username', 'email')
    ordering = ('-created_at',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'full_name',
        'phone',
        'total_amount',
        'payment_method',
        'payment_status',
        'status',
        'transaction_id',
        'created_at',
    )
    list_filter = ('status', 'payment_status', 'payment_method', 'created_at')
    search_fields = ('full_name', 'phone', 'user__username', 'transaction_id')
    list_editable = ('status', 'payment_status')
    inlines = [OrderItemInline]