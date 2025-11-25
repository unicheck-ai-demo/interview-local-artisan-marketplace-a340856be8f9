# Interview Tasks

## Task 1: Bug - Full Quantity Order Rejection

Symptom:
When a customer attempts to place an order for a product with a quantity that exactly matches the available stock, the system rejects the order and reports "Not enough inventory for product {name}". This prevents valid purchases.

Expected Behavior:
The system should allow purchases where the requested quantity is equal to the available inventory, reducing stock to zero and successfully creating the order.