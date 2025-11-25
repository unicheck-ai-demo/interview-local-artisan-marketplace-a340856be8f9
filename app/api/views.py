from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from django.db import DatabaseError, connection
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Customer, Order, Product, Seller
from app.services import OrderService, ProductService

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

    @action(detail=False, methods=['get'], url_path='near')
    def near(self, request):
        lat = request.query_params.get('lat')
        lng = request.query_params.get('lng')
        radius = request.query_params.get('radius', 5)  # default 5 km
        if lat is None or lng is None:
            return Response({'detail': 'lat and lng required'}, status=400)
        try:
            point = Point(float(lng), float(lat))
        except ValueError:
            return Response({'detail': 'Invalid coordinates'}, status=400)
        qs = Product.objects.filter(location__distance_lte=(point, D(km=float(radius)))).order_by('id')
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='popular')
    def popular(self, request):
        products = ProductService.get_popular_products(limit=10)
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('user').all().order_by('id')
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        return Customer.objects.select_related('user').all().order_by('id')

    @action(detail=False, methods=['get'], url_path='recommendations', permission_classes=[IsAuthenticated])
    def recommendations(self, request):
        try:
            customer = Customer.objects.get(user=request.user)
        except Customer.DoesNotExist:
            raise PermissionDenied('You must be a customer to get recommendations')
        limit_param = request.query_params.get('limit', 5)
        try:
            limit = int(limit_param)
        except ValueError:
            return Response({'detail': 'Invalid limit parameter'}, status=status.HTTP_400_BAD_REQUEST)
        recommendations = ProductService.get_recommendations(customer, limit=limit)
        serializer = ProductSerializer(recommendations, many=True)
        return Response(serializer.data)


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
