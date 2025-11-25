import pytest
from django.contrib.gis.geos import Point
from django.urls import reverse
from rest_framework import status

from app.models import Product, Seller

pytestmark = pytest.mark.django_db


def test_product_geo_search(authenticated_api_client, user):
    seller = Seller.objects.create(user=user, name='GeoSeller', description='desc', location=Point(0, 0))
    Product.objects.create(
        seller=seller, name='Plate', description='A nice plate', price=20.0, quantity=10, location=Point(0.02, 0.02)
    )
    Product.objects.create(
        seller=seller, name='Mug', description='A nice mug', price=15.0, quantity=5, location=Point(10, 10)
    )
    url = reverse('api:product-near')
    response = authenticated_api_client.get(f'{url}?lat=0.01&lng=0.01&radius=5')
    assert response.status_code == status.HTTP_200_OK
    items = response.data['results'] if 'results' in response.data else response.data
    names = [x['name'] for x in items]
    assert 'Plate' in names
    assert 'Mug' not in names
