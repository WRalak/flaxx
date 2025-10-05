from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models import db, Item, Category, Favorite

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

# Get all items or filter by category
@app.route('/api/items', methods=['GET'])
def get_items():
    category_id = request.args.get('category_id')
    if category_id:
        items = Item.query.filter_by(category_id=category_id).all()
    else:
        items = Item.query.all()
    return jsonify([{
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'price': item.price,
        'category_id': item.category_id,
        'image_url': item.image_url
    } for item in items])

# Get a single item by ID
@app.route('/api/items/<int:id>', methods=['GET'])
def get_item(id):
    item = Item.query.get_or_404(id)
    return jsonify({
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'price': item.price,
        'category_id': item.category_id,
        'image_url': item.image_url
    })

# Create a new item
@app.route('/api/items', methods=['POST'])
def create_item():
    data = request.get_json()
    item = Item(
        name=data['name'],
        description=data.get('description'),
        price=data['price'],
        category_id=data['category_id'],
        image_url=data.get('image_url')
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({'message': 'Item created', 'id': item.id}), 201

# Update an item
@app.route('/api/items/<int:id>', methods=['PUT'])
def update_item(id):
    item = Item.query.get_or_404(id)
    data = request.get_json()
    item.name = data.get('name', item.name)
    item.description = data.get('description', item.description)
    item.price = data.get('price', item.price)
    item.category_id = data.get('category_id', item.category_id)
    item.image_url = data.get('image_url', item.image_url)
    db.session.commit()
    return jsonify({'message': 'Item updated'})

# Delete an item
@app.route('/api/items/<int:id>', methods=['DELETE'])
def delete_item(id):
    item = Item.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Item deleted'})

# Get all categories
@app.route('/api/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([{
        'id': category.id,
        'name': category.name
    } for category in categories])

# Create a new category
@app.route('/api/categories', methods=['POST'])
def create_category():
    data = request.get_json()
    category = Category(name=data['name'])
    db.session.add(category)
    db.session.commit()
    return jsonify({'message': 'Category created', 'id': category.id}), 201

# Add item to favorites
@app.route('/api/favorites', methods=['POST'])
def add_favorite():
    data = request.get_json()
    favorite = Favorite(user_id=data['user_id'], item_id=data['item_id'])
    db.session.add(favorite)
    db.session.commit()
    return jsonify({'message': 'Added to favorites'}), 201

# Get user's favorite items
@app.route('/api/favorites/<int:user_id>', methods=['GET'])
def get_favorites(user_id):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    items = Item.query.filter(Item.id.in_([f.item_id for f in favorites])).all()
    return jsonify([{
        'id': item.id,
        'name': item.name,
        'description': item.description,
        'price': item.price,
        'category_id': item.category_id,
        'image_url': item.image_url
    } for item in items])

# Remove item from favorites
@app.route('/api/favorites/<int:user_id>/<int:item_id>', methods=['DELETE'])
def remove_favorite(user_id, item_id):
    favorite = Favorite.query.filter_by(user_id=user_id, item_id=item_id).first_or_404()
    db.session.delete(favorite)
    db.session.commit()
    return jsonify({'message': 'Removed from favorites'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
