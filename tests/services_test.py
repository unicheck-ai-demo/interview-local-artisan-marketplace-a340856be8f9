import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point

from app.services import CustomerService, OrderService, ProductService, SellerService

pytestmark = pytest.mark.django_db


def test_seller_and_product_service():
    User = get_user_model()
    user = User.objects.create_user(username='serviceuser', password='Pwd1234$')
    seller = SellerService.create_seller(user, 'Woodworks', 'Wooden crafts', Point(10, 10))
    assert seller.name == 'Woodworks'

    product = ProductService.create_product(seller, 'Bowl', 'Wooden bowl', 30.5, 10, Point(10, 10))
    assert product.name == 'Bowl'
    products = ProductService.list_products()
    assert product in products


def test_order_service():
    User = get_user_model()
    user = User.objects.create_user(username='cust1', password='PwdCust1!')
    customer = CustomerService.create_customer(user, Point(5, 5))

    seller_user = User.objects.create_user(username='seller1', password='PwdSeller1!')
    seller = SellerService.create_seller(seller_user, 'Metalworks', 'Metal things', Point(5, 5))
    product = ProductService.create_product(seller, 'Knife', 'Steel knife', 15.0, 5, Point(5, 5))

    order = OrderService.create_order(customer, [{'product': product, 'quantity': 2}])
    assert order.total_amount == 30.0
    assert order.customer == customer
    assert order.items.count() == 1
