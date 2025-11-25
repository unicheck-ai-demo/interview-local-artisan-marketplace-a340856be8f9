import pytest
from django.contrib.gis.geos import Point
from django.urls import reverse
from rest_framework import status

from app.models import Seller

pytestmark = pytest.mark.django_db


def test_seller_create_list(authenticated_api_client):
    url = reverse('api:seller-list')
    data = {'name': 'Test Seller', 'description': 'Cool crafts', 'location': {'lat': 51.5, 'lng': -0.1}}
    response = authenticated_api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    list_response = authenticated_api_client.get(url)
    assert list_response.status_code == status.HTTP_200_OK
    sellers = list_response.data['results'] if 'results' in list_response.data else list_response.data
    assert any(s['name'] == 'Test Seller' for s in sellers)


def test_product_create_list(authenticated_api_client, user):
    seller = Seller.objects.create(user=user, name='MySeller', description='desc', location=Point(10, 10))
    url = reverse('api:product-list')
    data = {
        'name': 'Basket',
        'description': 'Handmade basket',
        'price': 14.50,
        'quantity': 5,
        'location': {'lat': 10, 'lng': 10},
    }
    authenticated_api_client.force_authenticate(user=user)
    response = authenticated_api_client.post(url, data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    list_response = authenticated_api_client.get(url)
    assert list_response.status_code == status.HTTP_200_OK
    products = list_response.data['results'] if 'results' in list_response.data else list_response.data
    assert any(p['name'] == 'Basket' for p in products)
