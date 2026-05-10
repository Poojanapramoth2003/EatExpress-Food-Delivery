from django.contrib import admin

from . import models


admin.site.register(models.Category)
admin.site.register(models.Food)
admin.site.register(models.Wishlist)
admin.site.register(models.Cart)


@admin.register(models.DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'place',
        'pincode',
        'latitude',
        'longitude',
    )

    search_fields = (
        'user__username',
        'house_or_building_name',
        'landmark',
        'place',
        'pincode',
    )


@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'order_id',
        'user',
        'tracking_status',
        'order_placed',
        'payment_method',
        'total_price',
        'estimated_delivery_time',
    )

    list_filter = (
        'tracking_status',
        'order_placed',
        'payment_method',
    )

    search_fields = (
        'order_id',
        'user__username',
        'tracking_note',
    )

    filter_horizontal = ('foods',)

    fieldsets = (
        (
            'Order',
            {
                'fields': (
                    'user',
                    'order_id',
                    'foods',
                    'total_price',
                    'payment_method',
                    'delivery_address',
                    'order_placed',
                    'transaction_id',
                )
            },
        ),
        (
            'Tracking',
            {
                'fields': (
                    'tracking_status',
                    'tracking_note',
                    'estimated_delivery_time',
                    'rider_latitude',
                    'rider_longitude',
                )
            },
        ),
    )
