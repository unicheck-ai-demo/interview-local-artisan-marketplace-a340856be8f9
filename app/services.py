import json
from typing import List, Optional

from django.contrib.auth import get_user_model
from django.contrib.gis.geos import Point
from django.core.cache import cache
from django.db import transaction
from django.db.models import Sum

from .models import Customer, Order, OrderItem, Product, Seller

User = get_user_model()

POPULAR_PRODUCTS_CACHE_KEY = 'popular_products'
POPULAR_PRODUCTS_CACHE_TIMEOUT = 3600  # 1 hour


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

    @staticmethod
    def get_popular_products(limit: int = 10) -> List[Product]:
        cached = cache.get(POPULAR_PRODUCTS_CACHE_KEY)
        if cached is not None:
            ids = json.loads(cached)
            products = Product.objects.filter(id__in=ids)
            id_to_product = {p.id: p for p in products}
            return [id_to_product[i] for i in ids if i in id_to_product]
        qs = Product.objects.annotate(total_ordered=Sum('orderitem__quantity')).order_by('-total_ordered')[:limit]
        ids = [p.id for p in qs]
        cache.set(POPULAR_PRODUCTS_CACHE_KEY, json.dumps(ids), timeout=POPULAR_PRODUCTS_CACHE_TIMEOUT)
        return list(qs)

    @staticmethod
    def invalidate_popular_products_cache():
        cache.delete(POPULAR_PRODUCTS_CACHE_KEY)

    @staticmethod
    def get_recommendations(customer: Customer, limit: int = 5) -> List[Product]:
        raise NotImplementedError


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
        savepoint = transaction.savepoint()
        try:
            order = Order.objects.create(customer=customer, total_amount=0)
            total = 0
            product_ids = [item['product'].id for item in items]
            locked_products = Product.objects.select_for_update().filter(id__in=product_ids)
            locked_map = {p.id: p for p in locked_products}
            for item in items:
                product = locked_map[item['product'].id]
                quantity = item['quantity']
                if product.quantity <= quantity:
                    raise ValueError(f'Not enough inventory for product {product.name}')
                product.quantity -= quantity
                product.save()
                price = product.price
                OrderItem.objects.create(order=order, product=product, quantity=quantity, price=price)
                total += price * quantity
            order.total_amount = total
            order.save()
            ProductService.invalidate_popular_products_cache()
            transaction.savepoint_commit(savepoint)
            return order
        except Exception as e:
            transaction.savepoint_rollback(savepoint)
            raise e

    @staticmethod
    def list_orders_for_customer(customer: Customer) -> List[Order]:
        return list(Order.objects.filter(customer=customer))

    @staticmethod
    def get_order(pk: int) -> Optional[Order]:
        return Order.objects.filter(pk=pk).first()
