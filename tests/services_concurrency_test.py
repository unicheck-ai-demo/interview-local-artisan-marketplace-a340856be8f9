from concurrent.futures import ThreadPoolExecutor

import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point

from app.services import CustomerService, OrderService, ProductService, SellerService

pytestmark = pytest.mark.django_db


def test_order_concurrency_inventory():
    User = get_user_model()
    user = User.objects.create_user(username='concu', password='ZZ11aabb')
    seller = SellerService.create_seller(user, 'BulkShop', 'wholesale', Point(0, 0))
    product = ProductService.create_product(seller, 'BigJar', 'Big Jar', 100, 5, Point(0, 0))

    cust1 = User.objects.create_user(username='buyer1', password='buyer1')
    c1 = CustomerService.create_customer(cust1, Point(1, 1))
    cust2 = User.objects.create_user(username='buyer2', password='buyer2')
    c2 = CustomerService.create_customer(cust2, Point(2, 2))

    def place():
        OrderService.create_order(c1, [{'product': product, 'quantity': 3}])

    def place2():
        OrderService.create_order(c2, [{'product': product, 'quantity': 3}])

    with ThreadPoolExecutor(max_workers=2) as executor:
        fs1 = executor.submit(place)
        fs2 = executor.submit(place2)
        results = []
        for f in [fs1, fs2]:
            try:
                f.result()
                results.append(True)
            except Exception:
                results.append(False)
    # Only one order should succeed
    assert results.count(True) == 1
    assert results.count(False) == 1
