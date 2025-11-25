from django.contrib.gis.geos import Point
from rest_framework import serializers

from app.models import Customer, Order, OrderItem, Product, Seller


class LocationField(serializers.Field):
    def to_representation(self, value):
        return {'lat': value.y, 'lng': value.x} if value else None

    def to_internal_value(self, data):
        return Point(float(data['lng']), float(data['lat'])) if data else None


class SellerSerializer(serializers.ModelSerializer):
    location = LocationField()

    class Meta:
        model = Seller
        fields = ['id', 'user', 'name', 'description', 'location', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    location = LocationField()

    class Meta:
        model = Product
        fields = ['id', 'seller', 'name', 'description', 'price', 'quantity', 'location', 'created_at']
        read_only_fields = ['id', 'seller', 'created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price']
        read_only_fields = ['id', 'price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'customer', 'status', 'total_amount', 'items', 'created_at']
        read_only_fields = ['id', 'status', 'total_amount', 'created_at', 'customer']


class CustomerSerializer(serializers.ModelSerializer):
    location = LocationField()

    class Meta:
        model = Customer
        fields = ['id', 'user', 'location', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
