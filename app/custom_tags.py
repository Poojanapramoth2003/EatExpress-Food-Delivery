from django.template import Library
from django.core.exceptions import ObjectDoesNotExist

register = Library()

@register.simple_tag

def food_in_wishlist(request,uuid):

    if request.user and request.user.is_authenticated and request.user.role == 'User':

        try:

            return request.user.wishlist.foods.filter(uuid=uuid).exists()

        except ObjectDoesNotExist:

            return False
    
    return False

@register.simple_tag

def food_in_cart(request,uuid):

    if request.user and request.user.is_authenticated and request.user.role == 'User':

        try:

            return request.user.cart.foods.filter(uuid=uuid).exists()

        except ObjectDoesNotExist:

            return False
    
    return False

@register.simple_tag
def food_number(request):

    if request.user and request.user.is_authenticated and request.user.role == 'User':

        try:

            return request.user.cart.foods.all().count()

        except ObjectDoesNotExist:

            return 0

    return 0


@register.simple_tag
def wishlist_number(request):

    if request.user and request.user.is_authenticated and request.user.role == 'User':

        try:

            return request.user.wishlist.foods.all().count()

        except ObjectDoesNotExist:

            return 0

    return 0
