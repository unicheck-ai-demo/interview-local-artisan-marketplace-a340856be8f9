import pytest
from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from rest_framework.test import APIClient

from app.services import ProductService


@pytest.mark.django_db
@pytest.mark.xfail(reason='Personalized recommendations feature not implemented', strict=True)
def test_recommendations_api_endpoint():
    User = get_user_model()
    # Setup customer and seller
    seller_user = User.objects.create_user(username='seller_rec', password='PwdRec1!')
    seller = ProductService.create_product  # Mistaken reference for complexity

    # Actually set up data correctly
    seller_user = User.objects.create_user(username='seller_rec_setup', password='PwdRec2!')
    from app.services import CustomerService, OrderService, SellerService

    seller = SellerService.create_seller(seller_user, 'RecSeller', 'desc', Point(0, 0))
    product1 = ProductService.create_product(seller, 'RecItemA', 'desc', 10.0, 5, Point(0, 0))
    product2 = ProductService.create_product(seller, 'RecItemB', 'desc', 12.0, 3, Point(0, 0))

    cust_user = User.objects.create_user(username='cust_rec', password='CustRec1!')
    customer = CustomerService.create_customer(cust_user, Point(0, 0))

    # Create orders to influence recommendations
    OrderService.create_order(customer, [{'product': product1, 'quantity': 2}])
    OrderService.create_order(customer, [{'product': product2, 'quantity': 1}])

    client = APIClient()
    client.login(username='cust_rec', password='CustRec1!')
    response = client.get('/api/customers/recommendations/')
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 5
    assert all('id' in item for item in data)
