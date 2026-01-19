# Restaurant Review API

A Flask REST API for managing restaurants, customers, and reviews.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Seed the database (optional):
```bash
python seed.py
```

## API Endpoints

### Restaurants

- `GET /restaurants` - Get all restaurants
- `GET /restaurants/<id>` - Get restaurant with reviews
- `POST /restaurants` - Create restaurant
- `DELETE /restaurants/<id>` - Delete restaurant

### Customers

- `GET /customers` - Get all customers
- `GET /customers/<id>` - Get customer with reviews
- `POST /customers` - Create customer

### Reviews

- `GET /reviews` - Get all reviews with nested data
- `GET /reviews/<id>` - Get specific review
- `POST /reviews` - Create review
- `PATCH /reviews/<id>` - Update review
- `DELETE /reviews/<id>` - Delete review

## Models

### Restaurant
- `id`: Primary key
- `name`: String (required)
- `address`: String (required)
- `reviews`: One-to-many relationship

### Customer
- `id`: Primary key
- `first_name`: String (required)
- `last_name`: String (required)
- `reviews`: One-to-many relationship

### Review
- `id`: Primary key
- `star_rating`: Integer 1-5 (required)
- `comment`: Text (optional)
- `created_at`: DateTime
- `restaurant_id`: Foreign key (required)
- `customer_id`: Foreign key (required)

## Validations

- Review star_rating must be 1-5
- All required fields validated
- Foreign key relationships enforced
- Proper error messages returned

## Response Format

All responses return JSON with appropriate HTTP status codes:
- 200: Success
- 201: Created
- 204: No Content (delete)
- 400: Bad Request
- 404: Not Found