import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point

from app.models import Customer, Product, Seller

pytestmark = pytest.mark.django_db


def test_create_seller_and_product():
    User = get_user_model()
    user = User.objects.create_user(username='selleruser', password='pwd!1234')
    seller = Seller.objects.create(
        user=user, name='Pottery Shop', description='Handmade pottery', location=Point(12.5, 41.9)
    )
    assert seller.name == 'Pottery Shop'
    assert seller.location.x == 12.5
    assert seller.location.y == 41.9

    product = Product.objects.create(
        seller=seller, name='Vase', description='Ceramic vase', price=25.50, quantity=15, location=Point(12.5, 41.9)
    )
    assert product.name == 'Vase'
    assert product.seller == seller


def test_create_customer():
    User = get_user_model()
    user = User.objects.create_user(username='customeruser', password='pwd!5678')
    customer = Customer.objects.create(user=user, location=Point(-73.9, 40.7))
    assert customer.user.username == 'customeruser'
    assert customer.location.x == -73.9
    assert customer.location.y == 40.7
