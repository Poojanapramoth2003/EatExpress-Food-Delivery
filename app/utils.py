import random
import string

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from .models import Order   


def generate_password():
    return ''.join(random.choices(
        string.ascii_letters + string.digits,
        k=8
    ))


def send_email(subject, recipient, template, context):

    content = render_to_string(template, context)

    email = EmailMultiAlternatives(
        subject=subject,
        body=content,
        from_email=settings.EMAIL_HOST_USER,   
        to=[recipient]
    )

    email.attach_alternative(content, "text/html")
    email.send()


def generate_otp():
    return ''.join(random.choices(string.digits, k=4))


def generate_order_id():

    while True:
        order_id = 'FOOD-' + ''.join(random.choices(string.digits, k=6))

        if not Order.objects.filter(order_id=order_id).exists():
            return order_id