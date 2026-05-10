from django.db import models

import uuid

from django.db.models import Sum



class BaseClass(models.Model):

    uuid=models.UUIDField (unique=True,default=uuid.uuid4)

    active_status=models.BooleanField(default=True)

    created_at=models.DateTimeField(auto_now_add=True)

    update_at=models.DateTimeField(auto_now=True)

    class Meta:

        abstract=True

class Category(BaseClass):
    
    name = models.CharField(max_length=30)

    def __str__(self):

        return self.name
    
    class Meta:

        verbose_name='Categories'

        verbose_name_plural='Categories'

class Food(BaseClass):

    name = models.CharField(max_length=50)

    description=models.TextField()

    photo=models.ImageField(upload_to='food-images')

    category=models.ForeignKey('Category',on_delete=models.CASCADE)

    is_available=models.BooleanField(default=True)

    price=models.FloatField()

    def __str__(self):

        return self.name
    
    class Meta:

        verbose_name="Foods"

        verbose_name_plural="Foods"
class Wishlist(BaseClass):

    user = models.OneToOneField('authentication.Profile',on_delete=models.CASCADE)
    foods = models.ManyToManyField('Food')

    def __str__(self):

        return f'{self.user.username} wishlist'
    
    class Meta:

        verbose_name = 'Wishlists'
        
        verbose_name_plural = 'Wishlists'

class Cart(BaseClass):

    user = models.OneToOneField('authentication.Profile',on_delete=models.CASCADE)

    foods = models.ManyToManyField('Food')

    def __str__(self):

        return f'{self.user.username} cart'
    
    class Meta:

        verbose_name = 'Carts'
        
        verbose_name_plural = 'Carts'

    @property
    def get_total(self):

        total = self.foods.aggregate(total=Sum('price')).get('total')

        return total if total else 0

class PaymentMethodChoice(models.TextChoices):

    COD = 'COD','COD'

    ONLINE ='Online','Online'


class OrderTrackingStatusChoice(models.TextChoices):

    PENDING = 'Pending', 'Pending'

    CONFIRMED = 'Confirmed', 'Confirmed'

    PREPARING = 'Preparing', 'Preparing'

    OUT_FOR_DELIVERY = 'Out For Delivery', 'Out For Delivery'

    DELIVERED = 'Delivered', 'Delivered'

    CANCELLED = 'Cancelled', 'Cancelled'


class DeliveryAddress(BaseClass):
    
    user = models.ForeignKey('authentication.Profile',on_delete=models.CASCADE,related_name='deliveryaddress')

    house_or_building_name = models.CharField(max_length=30)

    landmark = models.CharField(max_length=20)

    place =models.CharField(max_length=15)

    pincode = models.CharField(max_length=6)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    def __str__(self):

        return f'{self.user.username} Delivery Addresses'
    
    class Meta:

        verbose_name = 'Delivery Addresses'
        
        verbose_name_plural = 'Delivery Addresses'




class Order(BaseClass):

    user = models.ForeignKey('authentication.Profile',on_delete=models.CASCADE)

    order_id = models.CharField(max_length=10)

    foods = models.ManyToManyField('Food')

    total_price = models.FloatField()

    payment_method = models.CharField(max_length=10,choices=PaymentMethodChoice.choices,null=True,blank=True)

    delivery_address = models.ForeignKey('DeliveryAddress',on_delete=models.CASCADE,null=True,blank=True)

    order_placed = models.BooleanField(default=False)

    ordered_at = models.DateTimeField(auto_now_add=True)

    transaction_id = models.CharField(max_length=100, null=True, blank=True)

    tracking_status = models.CharField(
        max_length=20,
        choices=OrderTrackingStatusChoice.choices,
        default=OrderTrackingStatusChoice.PENDING
    )

    tracking_note = models.CharField(max_length=255, blank=True)

    rider_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    rider_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    estimated_delivery_time = models.DateTimeField(null=True, blank=True)



    def __str__(self):

        return f'{self.user.username}-{ self.order_id}'
    
    class Meta:

        verbose_name = 'Orders'
        
        verbose_name_plural = 'Orders'




    




    






    

