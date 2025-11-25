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

## Task 3: New Feature - Personalized Product Recommendations

Symptom:
Customers do not have access to any personalized product suggestions, leaving the storefront feeling static and impersonal.

Expected Behavior:
The system should provide an API endpoint allowing authenticated customers to retrieve a list of recommended products. Recommendations should consider past purchase history and the customer’s location to prioritize relevance. The endpoint should accept an optional `limit` query parameter (default 5) to control the number of returned products.
