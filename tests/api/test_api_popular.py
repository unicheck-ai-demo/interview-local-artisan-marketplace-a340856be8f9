import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from django.urls import reverse
from rest_framework import status

from app.models import Customer, Product, Seller

pytestmark = pytest.mark.django_db


def test_popular_products_cache(authenticated_api_client, user):
    seller = Seller.objects.create(user=user, name='PopSeller', description='desc', location=Point(1, 1))
    cust_user = get_user_model().objects.create_user(username='customerp', password='Ppop!!123')
    customer = Customer.objects.create(user=cust_user, location=Point(1, 1))
    product1 = Product.objects.create(
        seller=seller, name='Ring', description='R', price=12, quantity=20, location=Point(1, 1)
    )
    product2 = Product.objects.create(
        seller=seller, name='Pin', description='P', price=6, quantity=30, location=Point(1, 1)
    )

    order_url = reverse('api:order-list')
    authenticated_api_client.force_authenticate(user=cust_user)
    order_data = {'items': [{'product': product1.id, 'quantity': 2}]}
    resp = authenticated_api_client.post(order_url, order_data, format='json')
    assert resp.status_code == status.HTTP_201_CREATED

    prod_url = reverse('api:product-popular')
    resp_pop = authenticated_api_client.get(prod_url)
    assert resp_pop.status_code == status.HTTP_200_OK
    datalist = resp_pop.data['results'] if 'results' in resp_pop.data else resp_pop.data
    names = [x['name'] for x in datalist]
    assert 'Ring' in names
