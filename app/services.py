from typing import List, Optional

from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from django.db import transaction

from .models import Customer, Order, OrderItem, Product, Seller

User = get_user_model()


class SellerService:
    @staticmethod
    def create_seller(user: User, name: str, description: str, location: Point) -> Seller:
        return Seller.objects.create(user=user, name=name, description=description, location=location)

    @staticmethod
    def list_sellers() -> List[Seller]:
        return list(Seller.objects.all())

    @staticmethod
    def get_seller(pk: int) -> Optional[Seller]:
        return Seller.objects.filter(pk=pk).first()


class ProductService:
    @staticmethod
    def create_product(
        seller: Seller, name: str, description: str, price: float, quantity: int, location: Point
    ) -> Product:
        return Product.objects.create(
            seller=seller, name=name, description=description, price=price, quantity=quantity, location=location
        )

    @staticmethod
    def list_products() -> List[Product]:
        return list(Product.objects.all())

    @staticmethod
    def get_product(pk: int) -> Optional[Product]:
        return Product.objects.filter(pk=pk).first()


class CustomerService:
    @staticmethod
    def create_customer(user: User, location: Point) -> Customer:
        return Customer.objects.create(user=user, location=location)

    @staticmethod
    def list_customers() -> List[Customer]:
        return list(Customer.objects.all())

    @staticmethod
    def get_customer(pk: int) -> Optional[Customer]:
        return Customer.objects.filter(pk=pk).first()


class OrderService:
    @staticmethod
    @transaction.atomic
    def create_order(customer: Customer, items: list) -> Order:
        order = Order.objects.create(customer=customer, total_amount=0)
        total = 0
        for item in items:
            product: Product = item['product']
            quantity: int = item['quantity']
            price = product.price
            OrderItem.objects.create(order=order, product=product, quantity=quantity, price=price)
            total += price * quantity
        order.total_amount = total
        order.save()
        return order

    @staticmethod
    def list_orders_for_customer(customer: Customer) -> List[Order]:
        return list(Order.objects.filter(customer=customer))

    @staticmethod
    def get_order(pk: int) -> Optional[Order]:
        return Order.objects.filter(pk=pk).first()
