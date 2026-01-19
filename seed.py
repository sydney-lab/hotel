from app import app, db, Restaurant, Customer, Review

def seed_data():
    with app.app_context():
        # Clear existing data
        Review.query.delete()
        Restaurant.query.delete()
        Customer.query.delete()
        
        # Create restaurants
        restaurants = [
            Restaurant(name="The Golden Spoon", address="123 Main St, New York, NY"),
            Restaurant(name="Pasta Palace", address="456 Oak Ave, Los Angeles, CA"),
            Restaurant(name="Burger Barn", address="789 Pine Rd, Chicago, IL")
        ]
        
        # Create customers
        customers = [
            Customer(first_name="John", last_name="Doe"),
            Customer(first_name="Jane", last_name="Smith"),
            Customer(first_name="Mike", last_name="Johnson")
        ]
        
        db.session.add_all(restaurants + customers)
        db.session.commit()
        
        # Create reviews
        reviews = [
            Review(star_rating=5, comment="Excellent food and service!", restaurant_id=1, customer_id=1),
            Review(star_rating=4, comment="Great pasta, will come back.", restaurant_id=2, customer_id=2),
            Review(star_rating=3, comment="Good burgers but slow service.", restaurant_id=3, customer_id=3),
            Review(star_rating=5, comment="Amazing experience!", restaurant_id=1, customer_id=2)
        ]
        
        db.session.add_all(reviews)
        db.session.commit()
        
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_data()