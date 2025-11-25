import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_token_obtain():
    User = get_user_model()
    user = User.objects.create_user(username='auth_user', password='supersecret!')
    url = reverse('api:get-auth-token')
    client = APIClient()
    response = client.post(url, {'username': 'auth_user', 'password': 'supersecret!'}, format='json')
    assert response.status_code == status.HTTP_200_OK
    assert 'token' in response.data


def test_token_auth_protection(api_client, user):
    protected_url = reverse('api:seller-list')
    response = api_client.post(
        protected_url, {'name': 'X', 'description': 'Y', 'location': {'lat': 0, 'lng': 0}}, format='json'
    )
    assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
