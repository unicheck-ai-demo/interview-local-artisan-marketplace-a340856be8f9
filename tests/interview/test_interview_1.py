import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point

from app.services import CustomerService, OrderService, ProductService, SellerService


@pytest.mark.django_db
@pytest.mark.xfail(reason='Full stock orders are incorrectly rejected', strict=True)
def test_order_full_stock():
    User = get_user_model()
    user = User.objects.create_user(username='cust_full', password='PwdFull1!')
    customer = CustomerService.create_customer(user, Point(1, 1))
    seller_user = User.objects.create_user(username='seller_full', password='PwdFull2!')
    seller = SellerService.create_seller(seller_user, 'FullSeller', 'desc', Point(1, 1))
    product = ProductService.create_product(seller, 'FullItem', 'desc', 10.0, 3, Point(1, 1))
    order = OrderService.create_order(customer, [{'product': product, 'quantity': 3}])
    assert order.total_amount == 30.0
