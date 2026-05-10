from decimal import Decimal, InvalidOperation

from django.shortcuts import render,redirect,get_object_or_404

# Create your views here.
from django.views import View

from .models import (
    Wishlist,
    Cart,
    Order,
    DeliveryAddress,
    Food,
    PaymentMethodChoice,
    OrderTrackingStatusChoice,
)

from .forms import FoodForm

from django.db.models import Q

from django.contrib.auth.decorators import login_required

from django.utils.decorators import method_decorator
from django.contrib import messages

from authentication.permissions import allowed_permission_roles

from app.utils import generate_order_id

from payment.models import Payment


TRACKING_STEPS = [
    OrderTrackingStatusChoice.PENDING,
    OrderTrackingStatusChoice.CONFIRMED,
    OrderTrackingStatusChoice.PREPARING,
    OrderTrackingStatusChoice.OUT_FOR_DELIVERY,
    OrderTrackingStatusChoice.DELIVERED,
]


def get_cart_for_user(user):

    cart, _ = Cart.objects.get_or_create(user=user)

    return cart


def sync_pending_order_from_cart(user, cart):

    foods = cart.foods.filter(active_status=True)

    total_price = cart.get_total

    order = Order.objects.filter(
        user=user,
        order_placed=False
    ).order_by('-created_at').first()

    if order:

        order.total_price = total_price
        order.save()
        order.foods.set(foods)

    else:

        order = Order.objects.create(
            user=user,
            order_id=generate_order_id(),
            total_price=total_price
        )

        order.foods.set(foods)

    return order, foods


def clean_coordinate(value, minimum, maximum):

    if not value:

        return None

    try:

        coordinate = Decimal(value)

    except (InvalidOperation, TypeError):

        return None

    if coordinate < Decimal(str(minimum)) or coordinate > Decimal(str(maximum)):

        return None

    return coordinate


def build_tracking_steps(order):

    if order.tracking_status == OrderTrackingStatusChoice.CANCELLED:

        return [
            {
                'label': status.label,
                'done': False,
                'active': False
            }
            for status in TRACKING_STEPS
        ]

    try:

        current_index = TRACKING_STEPS.index(order.tracking_status)

    except ValueError:

        current_index = 0

    return [
        {
            'label': status.label,
            'done': index <= current_index,
            'active': index == current_index
        }
        for index, status in enumerate(TRACKING_STEPS)
    ]


def get_map_links(latitude, longitude):

    if latitude is None or longitude is None:

        return None

    coordinates = f'{latitude},{longitude}'

    return {
        'open_url': f'https://www.google.com/maps?q={coordinates}',
        'embed_url': f'https://maps.google.com/maps?q={coordinates}&z=15&output=embed',
    }




class HomeView(View):

    template = "foods/home.html"

    def get(self, request, *args, **kwargs):

        query = request.GET.get('query')

        foods = Food.objects.filter(active_status=True)

        data = {
            'foods': foods,
            'italian_foods': foods.filter(category__name='Italian'),
            'korean_foods': foods.filter(category__name='Korean'),
            'south_indian_foods': foods.filter(category__name='South Indian'),
            'mediterranean_foods': foods.filter(category__name='Mediterranean'),
        }

        if query:

            search_results = foods.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(category__name__icontains=query)
            )

            data["search_results"] = search_results
            data["query"] = query

        return render(request, self.template, context=data)
    

class AddFoodView(View):

    template='foods/add-a-food.html'

    form_class=FoodForm

    def get(self,request,*args,**kwargs):

        form=self.form_class(initial={'active_status': True, 'is_available': True})
        
        

        data={'form':form}
        
        return render(request,self.template,context=data)
    
    def post(self,request,*args,**kwargs):

        
        form=self.form_class(request.POST,request.FILES)

        if form.is_valid():
            
            food = form.save(commit=False)

            food.active_status = True

            food.save()

            messages.success(request, f'{food.name} added successfully.')
            
            return redirect('foodlist')
        
        data={'form':form}

        return render(request,self.template,context=data)
    
class FoodDetailsView(View):

    template= 'foods/food-detail.html'

  

    def get(self,request,*args,**kwargs):

        uuid=kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

   

        data={'foods':foods}

        return render(request,self.template,context=data)
    




@method_decorator(allowed_permission_roles(['Admin']),name='dispatch')
class FoodEditView(View):

    template='foods/food-edit.html'
    
    form_class= FoodForm

    def get(self,request,*args,**kwargs):

        
        uuid=kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

        form=self.form_class(instance=foods)

        data={'form':form}
        
        return render(request,self.template,context=data)

    def post(self,request,*args,**kwargs):

        uuid=kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

        form=self.form_class(request.POST,request.FILES,instance=foods)

        if form.is_valid():

            form.save()

            return redirect('food-detail',uuid=foods.uuid)
        
        data= {'form':form}

        return render(request,self.template,context=data)
    


@method_decorator(allowed_permission_roles(['Admin']),name='dispatch')    
class FoodDeleteView(View):
    
    def get(self,request,*args,**kwargs):

        uuid=kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

        foods.active_status=False

        foods.save()

        messages.success(request, f'{foods.name} deleted successfully.')
        
        return redirect('foodlist')
    


@method_decorator(allowed_permission_roles(['User']), name='dispatch')
class AddtoWishlist(View):

    def get(self,request,*args,**kwargs):
        
        uuid = self.kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

        wishlist,_ =Wishlist.objects.get_or_create(user=request.user)

        wishlist.foods.add(foods)

        return redirect(request.META.get('HTTP_REFERER') or 'home')


    
@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class RemovefromWishlist(View):

    def get(self,request,*args,**kwargs):

        uuid = self.kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid)

        wishlist,_ = Wishlist.objects.get_or_create(user=request.user)

        wishlist.foods.remove(foods)

        return redirect(request.META.get('HTTP_REFERER') or 'wishlist')
    


@method_decorator(allowed_permission_roles(['User']),name='dispatch')        
class WishListView(View):

    template = 'foods/wishlist.html'

    def get(self, request, *args, **kwargs):

        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)

        wishlist_items = wishlist.foods.filter(active_status=True)

        context = {
            'wishlist_items': wishlist_items,
            'wishlist_count': wishlist_items.count()
        }

        return render(request, self.template, context)
    

@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class AddToCart(View):

    def get(self,request,*args,**kwargs):
        
        uuid = self.kwargs.get('uuid')

        foods=get_object_or_404(Food, uuid=uuid, active_status=True)

        cart = get_cart_for_user(request.user)

        cart.foods.add(foods)

        return redirect(request.META.get('HTTP_REFERER') or 'home')


@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class BuyNowView(View):

    def get(self, request, *args, **kwargs):

        uuid = self.kwargs.get('uuid')

        foods = get_object_or_404(Food, uuid=uuid, active_status=True)

        cart = get_cart_for_user(request.user)

        cart.foods.clear()

        cart.foods.add(foods)

        return redirect('checkout')
    
@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class RemovefromCart(View):

    def get(self,request,*args,**kwargs):


        uuid = kwargs.get('uuid')

        foods = get_object_or_404(Food, uuid=uuid)

        cart = get_cart_for_user(request.user)

        cart.foods.remove(foods)

        return redirect(request.META.get('HTTP_REFERER') or 'home')


@method_decorator(allowed_permission_roles(['User']), name='dispatch')
class CartListView(View):

    template = 'foods/cart-list.html'

    def get(self, request, *args, **kwargs):

        cart = get_cart_for_user(request.user)

        cart_items = cart.foods.filter(active_status=True)

        data = {
            'cart': cart,
            'cart_items': cart_items,
            'grand_total': cart.get_total
        }

        return render(request, self.template, context=data)
    
@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class CheckoutView(View):

    template = 'foods/checkout.html'
    
    def get(self,request,*args,**kwargs):

        user = request.user

        cart = get_cart_for_user(user)

        if not cart.foods.exists():

            messages.warning(request, 'Your cart is empty.')

            return redirect('menu')

        order, foods = sync_pending_order_from_cart(user, cart)

        data = {
            'order': order,
            'cart_items': foods,
            'grand_total': order.total_price
        }
        
        return render(request,self.template,context=data)

    def post(self, request, *args, **kwargs):

        user = request.user

        cart = get_cart_for_user(user)

        if not cart.foods.exists():

            messages.warning(request, 'Your cart is empty.')

            return redirect('menu')

        building = request.POST.get('building', '').strip()
        street = request.POST.get('street', '').strip()
        city = request.POST.get('city', '').strip()
        pincode = request.POST.get('pincode', '').strip()
        payment_method = request.POST.get('payment') or PaymentMethodChoice.COD
        latitude = clean_coordinate(request.POST.get('latitude'), -90, 90)
        longitude = clean_coordinate(request.POST.get('longitude'), -180, 180)

        order, foods = sync_pending_order_from_cart(user, cart)

        if not all([building, street, city, pincode]):

            messages.error(request, 'Please fill the delivery address.')

            data = {
                'order': order,
                'cart_items': foods,
                'grand_total': order.total_price
            }

            return render(request, self.template, context=data)

        if payment_method not in PaymentMethodChoice.values:

            payment_method = PaymentMethodChoice.COD

        address = DeliveryAddress.objects.create(
            user=user,
            house_or_building_name=building,
            landmark=street,
            place=city,
            pincode=pincode,
            latitude=latitude,
            longitude=longitude
        )

        order.delivery_address = address
        order.payment_method = payment_method
        order.order_placed = True
        order.tracking_status = (
            OrderTrackingStatusChoice.PENDING
            if payment_method == PaymentMethodChoice.ONLINE
            else OrderTrackingStatusChoice.CONFIRMED
        )
        order.tracking_note = (
            'Waiting for online payment.'
            if payment_method == PaymentMethodChoice.ONLINE
            else 'Order confirmed. Restaurant will start preparing soon.'
        )
        order.save()

        if payment_method == PaymentMethodChoice.ONLINE:

            payment, _ = Payment.objects.get_or_create(
                order=order,
                defaults={'amount': order.total_price}
            )

            payment.amount = order.total_price
            payment.save()

            return redirect('razorpay', uuid=payment.uuid)

        cart.foods.clear()

        messages.success(request, 'Order placed successfully.')
        
        return redirect('home')
    
@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class OrderPlacedView(View):

    def post(self,request,*args,**kwargs):

        order_uuid = kwargs.get('uuid')

        address_uuid = request.POST.get('address')

        payment_method = request.POST.get('payment')

        address = get_object_or_404(
            DeliveryAddress,
            user=request.user,
            uuid=address_uuid
        )

        order = get_object_or_404(Order, user=request.user, uuid=order_uuid)

        if payment_method not in PaymentMethodChoice.values:

            payment_method = PaymentMethodChoice.COD

        order.delivery_address = address

        order.payment_method = payment_method

        order.order_placed = True

        order.tracking_status = (
            OrderTrackingStatusChoice.PENDING
            if payment_method == PaymentMethodChoice.ONLINE
            else OrderTrackingStatusChoice.CONFIRMED
        )

        order.tracking_note = (
            'Waiting for online payment.'
            if payment_method == PaymentMethodChoice.ONLINE
            else 'Order confirmed. Restaurant will start preparing soon.'
        )

        order.save()

        payment =Payment.objects.filter(order=order)

        if payment.exists():

            payment = payment.first()

        else:

            payment = Payment.objects.create(order=order,amount=order.total_price)

        if payment_method == PaymentMethodChoice.ONLINE:

            return redirect('razorpay',uuid=payment.uuid)

        else:

            get_cart_for_user(request.user).foods.clear()

            messages.success(request, 'Order placed successfully.')
            
            return redirect('home')
        
class MenuView(View):
    template = 'foods/menu.html'

    def get(self, request, *args, **kwargs):
        foods = Food.objects.filter(active_status=True)
        data = {'foods': foods}
        return render(request, self.template, context=data)


@method_decorator(allowed_permission_roles(['Admin']),name='dispatch')
class FoodListView(View):

    template_name = 'foods/foodlist.html'

    def get(self, request, *args, **kwargs):

        foods = Food.objects.filter(active_status=True).select_related('category').order_by('name')

        return render(request, self.template_name, {'foods': foods})


@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class OrderListView(View):

    template_name = "foods/order-list.html"

    def get(self, request, *args, **kwargs):

        orders = Order.objects.filter(
            user=request.user,
            order_placed=True
        ).prefetch_related("foods").select_related("delivery_address").order_by("-ordered_at")

        return render(
            request,
            self.template_name,
            {"orders": orders}
        )


@method_decorator(allowed_permission_roles(['User']),name='dispatch')
class OrderTrackingView(View):

    template_name = "foods/order-tracking.html"

    def get(self, request, *args, **kwargs):

        order = get_object_or_404(
            Order.objects.prefetch_related("foods").select_related("delivery_address"),
            user=request.user,
            uuid=kwargs.get("uuid"),
            order_placed=True
        )

        delivery_map = None

        if order.delivery_address:

            delivery_map = get_map_links(
                order.delivery_address.latitude,
                order.delivery_address.longitude
            )

        rider_map = get_map_links(order.rider_latitude, order.rider_longitude)

        return render(
            request,
            self.template_name,
            {
                "order": order,
                "tracking_steps": build_tracking_steps(order),
                "delivery_map": delivery_map,
                "rider_map": rider_map,
            }
        )




    










