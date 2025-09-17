from app import create_app, db
from app.models import Product

app = create_app()

with app.app_context():
    # Clear existing products (optional)
    Product.query.delete()
    
    # Add 20 sample products
    products = [
        Product(name="Laptop", description="High-performance laptop", price=1200.00),
        Product(name="Smartphone", description="Latest model smartphone", price=800.00),
        Product(name="Headphones", description="Noise-cancelling headphones", price=150.00),
        Product(name="Backpack", description="Durable travel backpack", price=75.00),
        Product(name="Coffee Mug", description="Ceramic mug for coffee lovers", price=12.50),
        Product(name="Gaming Mouse", description="RGB gaming mouse", price=50.00),
        Product(name="Keyboard", description="Mechanical keyboard", price=100.00),
        Product(name="Monitor", description="24-inch Full HD monitor", price=200.00),
        Product(name="Webcam", description="HD webcam for video calls", price=70.00),
        Product(name="Smartwatch", description="Track your fitness and notifications", price=250.00),
        Product(name="Tablet", description="10-inch Android tablet", price=300.00),
        Product(name="Speaker", description="Bluetooth portable speaker", price=60.00),
        Product(name="Router", description="High-speed WiFi router", price=90.00),
        Product(name="External HDD", description="1TB external hard drive", price=80.00),
        Product(name="USB Flash Drive", description="64GB USB 3.0 flash drive", price=20.00),
        Product(name="Camera", description="Digital camera with zoom lens", price=400.00),
        Product(name="Tripod", description="Sturdy tripod for cameras", price=35.00),
        Product(name="Desk Lamp", description="LED desk lamp with adjustable brightness", price=25.00),
        Product(name="Notebook", description="100-page ruled notebook", price=5.00),
        Product(name="Pen Set", description="Set of 10 gel pens", price=8.00),
    ]

    db.session.add_all(products)
    db.session.commit()
    print("20 sample products added!")
