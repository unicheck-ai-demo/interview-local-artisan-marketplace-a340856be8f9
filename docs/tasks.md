# Interview Tasks

## Task 1: Bug - Full Stock Order Rejection

Symptom:
When a customer places an order for a product with a quantity equal to the available stock, the system rejects the purchase with a "Not enough inventory" error, preventing valid orders.

Expected Behavior:
The system should accept orders that match the full remaining stock, reduce inventory to zero, and complete the order creation.

## Task 2: Anti-pattern Refactoring - Caching Data Structures

Symptom:
The system serializes the list of popular product IDs to JSON and stores it in the cache as a string. This results in unnecessary serialization overhead and prevents leveraging the cache backend's ability to handle Python objects directly.

Expected Behavior:
The cache should store and retrieve the Python list of product IDs directly without JSON serialization, simplifying the code and improving performance.