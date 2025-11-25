# Interview Tasks

## Task 1: Bug - Full Stock Order Rejection

Symptom:
When a customer places an order for a product with a quantity equal to the available stock, the system rejects the purchase with a "Not enough inventory" error, preventing valid orders.

Expected Behavior:
The system should accept orders that match the full remaining stock, reduce inventory to zero, and complete the order creation.