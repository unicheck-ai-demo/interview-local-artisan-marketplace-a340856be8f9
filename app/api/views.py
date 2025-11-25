from django.db import DatabaseError, connection
from rest_framework import status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Customer, Order, Product, Seller
from app.services import OrderService

from .serializers import CustomerSerializer, OrderSerializer, ProductSerializer, SellerSerializer


class HealthCheckView(APIView):
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT PostGIS_Full_Version();')
                cursor.fetchone()
        except DatabaseError as e:
            return Response({'status': 'error', 'db': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        return Response({'status': 'ok'}, status=status.HTTP_200_OK)


class SellerViewSet(viewsets.ModelViewSet):
    queryset = Seller.objects.select_related('user').all().order_by('id')
    serializer_class = SellerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return Seller.objects.select_related('user').all().order_by('id')


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('seller').all().order_by('id')
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        try:
            seller = Seller.objects.get(user=self.request.user)
        except Seller.DoesNotExist:
            raise PermissionDenied('You must be a seller to add products')
        serializer.save(seller=seller)

    def get_queryset(self):
        return Product.objects.select_related('seller').all().order_by('id')


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('user').all().order_by('id')
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return Customer.objects.select_related('user').all().order_by('id')


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.select_related('customer').prefetch_related('items').all().order_by('id')
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        try:
            customer = Customer.objects.get(user=self.request.user)
        except Customer.DoesNotExist:
            raise PermissionDenied('You must be a customer to place orders')
        items = self.request.data.get('items', [])
        # Uses order service for order plus items creation
        order = OrderService.create_order(
            customer,
            items=[
                {'product': Product.objects.get(pk=item['product']), 'quantity': item['quantity']} for item in items
            ],
        )
        serializer.instance = order

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Order.objects.none()
        try:
            customer = Customer.objects.get(user=user)
            return (
                Order.objects.filter(customer=customer)
                .select_related('customer')
                .prefetch_related('items')
                .order_by('id')
            )
        except Customer.DoesNotExist:
            return Order.objects.none()
