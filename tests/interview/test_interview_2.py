import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from django.core.cache import cache

from app.services import POPULAR_PRODUCTS_CACHE_KEY, CustomerService, OrderService, ProductService, SellerService


@pytest.mark.django_db
@pytest.mark.xfail(
    reason='Caching anti-pattern: popular products are stored as JSON string instead of Python list', strict=True
)
def test_popular_products_cache_type():
    User = get_user_model()
    seller_user = User.objects.create_user(username='seller_cache', password='CachePwd1!')
    seller = SellerService.create_seller(seller_user, 'CacheSeller', 'desc', Point(0, 0))

    product1 = ProductService.create_product(seller, 'ItemA', 'desc', 5.0, 10, Point(0, 0))
    product2 = ProductService.create_product(seller, 'ItemB', 'desc', 3.0, 15, Point(0, 0))

    cust_user = User.objects.create_user(username='customer_cache', password='CustPwd2!')
    customer = CustomerService.create_customer(cust_user, Point(0, 0))

    order = OrderService.create_order(customer, [{'product': product1, 'quantity': 2}])
    # Trigger caching of popular products
    popular = ProductService.get_popular_products(limit=1)
    cached_value = cache.get(POPULAR_PRODUCTS_CACHE_KEY)
    assert isinstance(cached_value, list)
    assert all(isinstance(i, int) for i in cached_value)
    assert cached_value == [product1.id]
