from django.urls import include, path
from rest_framework.authtoken import views as drf_auth_views
from rest_framework.routers import DefaultRouter

from .views import CustomerViewSet, HealthCheckView, OrderViewSet, ProductViewSet, SellerViewSet

router = DefaultRouter()
router.register(r'sellers', SellerViewSet, basename='seller')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'customers', CustomerViewSet, basename='customer')

urlpatterns = [
    path('', include(router.urls)),
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('auth/token/', drf_auth_views.obtain_auth_token, name='get-auth-token'),
]

app_name = 'api'
