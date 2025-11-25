 1	# Interview Tasks
 2	
 3	## Task 1: Bug - Full Stock Order Rejection
 4	
 5	Symptom:
 6	When a customer places an order for a product with a quantity equal to the available stock, the system rejects the purchase with a "Not enough inventory" error, preventing valid orders.
 7	
 8	Expected Behavior:
 9	The system should accept orders that match the full remaining stock, reduce inventory to zero, and complete the order creation.
10	
11	## Task 2: Anti-pattern Refactoring - Caching Data Structures
12	
13	Symptom:
14	The system serializes the list of popular product IDs to JSON and stores it in the cache as a string. This results in unnecessary serialization overhead and prevents leveraging the cache backend's ability to handle Python objects directly.
15	
16	Expected Behavior:
17	The cache should store and retrieve the Python list of product IDs directly without JSON serialization, simplifying the code and improving performance.
18	
19	## Task 3: New Feature - Personalized Product Recommendations
20	
21	Symptom:
22	Customers do not have access to any personalized product suggestions, leaving the storefront feeling static and impersonal.
23	
24	Expected Behavior:
25	The system should provide an API endpoint allowing authenticated customers to retrieve a list of recommended products. Recommendations should consider past purchase history and the customer’s location to prioritize relevance. The endpoint should accept an optional `limit` query parameter (default 5) to control the number of returned products.