from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///restaurant_reviews.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Models
class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    
    reviews = db.relationship('Review', backref='restaurant', cascade='all, delete-orphan')
    
    def to_dict(self, include_reviews=False):
        data = {
            'id': self.id,
            'name': self.name,
            'address': self.address
        }
        if include_reviews:
            data['reviews'] = [review.to_dict() for review in self.reviews]
        return data

class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    
    reviews = db.relationship('Review', backref='customer', cascade='all, delete-orphan')
    
    def to_dict(self, include_reviews=False):
        data = {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': f"{self.first_name} {self.last_name}"
        }
        if include_reviews:
            data['reviews'] = [review.to_dict() for review in self.reviews]
        return data

class Review(db.Model):
    __tablename__ = 'reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    star_rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    
    def to_dict(self, include_relations=False):
        data = {
            'id': self.id,
            'star_rating': self.star_rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_relations:
            data['restaurant'] = self.restaurant.to_dict()
            data['customer'] = self.customer.to_dict()
        return data

# Validation functions
def validate_review_data(data):
    errors = []
    if 'star_rating' not in data:
        errors.append('star_rating is required')
    elif not isinstance(data['star_rating'], int) or data['star_rating'] < 1 or data['star_rating'] > 5:
        errors.append('star_rating must be an integer between 1 and 5')
    
    if 'restaurant_id' not in data:
        errors.append('restaurant_id is required')
    elif not isinstance(data['restaurant_id'], int):
        errors.append('restaurant_id must be an integer')
    
    if 'customer_id' not in data:
        errors.append('customer_id is required')
    elif not isinstance(data['customer_id'], int):
        errors.append('customer_id must be an integer')
    
    return errors

# Routes
@app.route('/restaurants', methods=['GET'])
def get_restaurants():
    restaurants = Restaurant.query.all()
    return jsonify([restaurant.to_dict() for restaurant in restaurants])

@app.route('/restaurants/<int:id>', methods=['GET'])
def get_restaurant(id):
    restaurant = Restaurant.query.get(id)
    if not restaurant:
        return jsonify({'error': 'Restaurant not found'}), 404
    return jsonify(restaurant.to_dict(include_reviews=True))

@app.route('/restaurants', methods=['POST'])
def create_restaurant():
    data = request.get_json()
    if not data or 'name' not in data or 'address' not in data:
        return jsonify({'error': 'name and address are required'}), 400
    
    restaurant = Restaurant(name=data['name'], address=data['address'])
    db.session.add(restaurant)
    db.session.commit()
    return jsonify(restaurant.to_dict()), 201

@app.route('/restaurants/<int:id>', methods=['DELETE'])
def delete_restaurant(id):
    restaurant = Restaurant.query.get(id)
    if not restaurant:
        return jsonify({'error': 'Restaurant not found'}), 404
    
    db.session.delete(restaurant)
    db.session.commit()
    return '', 204

@app.route('/customers', methods=['GET'])
def get_customers():
    customers = Customer.query.all()
    return jsonify([customer.to_dict() for customer in customers])

@app.route('/customers/<int:id>', methods=['GET'])
def get_customer(id):
    customer = Customer.query.get(id)
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404
    return jsonify(customer.to_dict(include_reviews=True))

@app.route('/customers', methods=['POST'])
def create_customer():
    data = request.get_json()
    if not data or 'first_name' not in data or 'last_name' not in data:
        return jsonify({'error': 'first_name and last_name are required'}), 400
    
    customer = Customer(first_name=data['first_name'], last_name=data['last_name'])
    db.session.add(customer)
    db.session.commit()
    return jsonify(customer.to_dict()), 201

@app.route('/reviews', methods=['GET'])
def get_reviews():
    reviews = Review.query.all()
    return jsonify([review.to_dict(include_relations=True) for review in reviews])

@app.route('/reviews/<int:id>', methods=['GET'])
def get_review(id):
    review = Review.query.get(id)
    if not review:
        return jsonify({'error': 'Review not found'}), 404
    return jsonify(review.to_dict(include_relations=True))

@app.route('/reviews', methods=['POST'])
def create_review():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON data required'}), 400
    
    errors = validate_review_data(data)
    if errors:
        return jsonify({'errors': errors}), 400
    
    # Check if restaurant and customer exist
    restaurant = Restaurant.query.get(data['restaurant_id'])
    if not restaurant:
        return jsonify({'error': 'Restaurant not found'}), 404
    
    customer = Customer.query.get(data['customer_id'])
    if not customer:
        return jsonify({'error': 'Customer not found'}), 404
    
    review = Review(
        star_rating=data['star_rating'],
        comment=data.get('comment', ''),
        restaurant_id=data['restaurant_id'],
        customer_id=data['customer_id']
    )
    
    db.session.add(review)
    db.session.commit()
    return jsonify(review.to_dict(include_relations=True)), 201

@app.route('/reviews/<int:id>', methods=['PATCH'])
def update_review(id):
    review = Review.query.get(id)
    if not review:
        return jsonify({'error': 'Review not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON data required'}), 400
    
    if 'star_rating' in data:
        if not isinstance(data['star_rating'], int) or data['star_rating'] < 1 or data['star_rating'] > 5:
            return jsonify({'error': 'star_rating must be an integer between 1 and 5'}), 400
        review.star_rating = data['star_rating']
    
    if 'comment' in data:
        review.comment = data['comment']
    
    db.session.commit()
    return jsonify(review.to_dict(include_relations=True))

@app.route('/reviews/<int:id>', methods=['DELETE'])
def delete_review(id):
    review = Review.query.get(id)
    if not review:
        return jsonify({'error': 'Review not found'}), 404
    
    db.session.delete(review)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)