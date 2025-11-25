# Local Artisan Marketplace

## Overview
A Django-powered e-commerce platform connecting local artisans and customers, featuring geo-aware product search, inventory management, transactional order processing, Redis caching for popular products, and personalized recommendations—all at city scale using strong PostGIS spatial support.

## Data Model
- **User**: Django Auth user.
- **Customer**: Linked 1:1 with User, stores user location (GeoDjango Point).
- **Seller**: Linked 1:1 with User, artisan profile, location (Point), products.
- **Product**: Multiple per Seller, includes name, description, price, quantity, location.
- **Order**: Linked to Customer, status (pending/paid/fulfilled/canceled), total amount, created transactionally.
- **OrderItem**: Each product in order, quantity, price at time of order.

## Core Features
- Seller registration/profile, product listing with location.
- Buyer registration/profile, ability to browse and order.
- Geo-aware search: find products within a radius using PostGIS.
- Order placement, status tracking, payment field, and fulfillment.
- Inventory management: stock decremented with row-level lock and concurrency safety.
- Popular products caching: list top products by demand in Redis, efficiently updated on new orders.
- API: Resource-based with DRF, read/write serializers, robust permission classes.
- Token and session authentication (DRF).

## Advanced Features
- Transactional order placement (savepoint, rollback on error).
- PostGIS power: spatial search, location filtering for products and sellers.
- Personalized recommendations (easily extensible via CTEs/analytics layer).
- Seller analytics (orders, trends, spatial heatmaps, extendable for dashboards).

## Services and Patterns
- Layered architecture (models, service layer, API views).
- Transactional service layer for order/business logic.
- Resource-based DRF API (ViewSets, routers, serializers).
- Redis used strictly for ephemeral, popular product cache with invalidation.
- All logic extends via single Django app (`app`), can be split further for microservices.

## Getting Started
- Install dependencies: `make setup`
- Apply migrations: `make migrate`
- Run tests: `make test`
- Run server: `make run`

## API
- Seller: `/api/sellers/` (CRUD)
- Product: `/api/products/`, `/api/products/near/?lat=...&lng=...` (geo search), `/api/products/popular/` (popular cached)
- Order: `/api/orders/` (create/view)
- Customer: `/api/customers/` (profile, location)
- Auth: `/api/auth/token/` for token auth

## Technologies
- Python 3.11
- Django 4+
- Django REST Framework
- PostgreSQL + PostGIS (spatial)
- Redis (ephemeral cache)
- pytest

## Design Considerations
- All changes to inventory processed with select_for_update for concurrency safety.
- Transaction.savepoint + rollback for multi-step order creation.
- Geo-aware queries never use raw SQL except for healthcheck.
- Permissions: sellers manage products, buyers manage orders.
- Caching implemented with robust invalidation on business events.

For more info, see code and open API endpoints.