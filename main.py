from flask import Flask,request,jsonify
import os
import json
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime,timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from dotenv import load_dotenv
load_dotenv()
import redis
redis_url = os.getenv("REDIS_URL")
if redis_url:
    r = redis.from_url(
        redis_url,
        decode_responses=True
    )
else:
    r = redis.Redis(
        host="localhost",
        port=6379,
        db=0,
        decode_responses=True
    )
app=Flask(__name__)
app.config["JWT_SECRET_KEY"]=os.getenv("JWT_SECRET_KEY")
jwt=JWTManager(app)
if not app.config["JWT_SECRET_KEY"]:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")
database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise RuntimeError("DATABASE_URL is missing")

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql://",
        1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
class User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String,nullable=False,unique=True)
    email=db.Column(db.String,nullable=False,unique=True)
    password=db.Column(db.String,nullable=False)
    created_at=db.Column(db.DateTime,default=lambda:datetime.now(timezone.utc))
    expenses = db.relationship(
        "Expense",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )
    def __repr__(self):
        return f"({self.id}-{self.username})"

class Expense(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    title=db.Column(db.String,nullable=False)
    amount=db.Column(db.Integer,nullable=False)
    category=db.Column(db.String)
    description = db.Column(db.String(255))
    user_id = db.Column(db.Integer,db.ForeignKey("user.id"),nullable=False)
@app.get("/redis-test")
def redis_test():
    try:
        r.set("test", "Redis is connected!")
        value = r.get("test")
        return jsonify({
            "message": value
        }), 200
    except redis.RedisError as e:
        return jsonify({
            "error": str(e)
        }), 500


@app.post("/register")
def register():
    data=request.get_json()
    if not data:
        return jsonify({"message": "JSON data required"}), 400
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    if not username or not email or not password:
        return jsonify({"message": "All fields are required"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already exists"}), 409
    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Username already exists"}), 409
    hashed_password = generate_password_hash(password)
    user = User(
        username=username,
        email=email,
        password=hashed_password
    )
    try:
        db.session.add(user)
        db.session.commit()
        return jsonify({
            "message": "Registered successfully"
        }), 201
    except Exception:
        db.session.rollback()
        return jsonify({"message": "Registration failed"}), 500


@app.post("/login")
def login():
    data=request.get_json()
    if not data:
        return jsonify ({"message":"json data required"}),400
    email=data['email']
    password=data['password']
    if not email or not password:
        return jsonify({"message":"email and password required"}),400
    user=User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"message":"invalid email or password"})
    if not check_password_hash(user.password,password):
         return jsonify({"message": "Invalid email or password"}), 401
    access_token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Login successful",
        "access_token": access_token
    }), 200


@app.post("/expenses")
@jwt_required()
def expense():
    data=request.get_json()
    user_id=int(get_jwt_identity())
    if not data:
        return jsonify({"message": "JSON data required"}), 400
    title=data['title']
    amount=data['amount']
    category=data['category']
    description=data['description']
    if not title or amount is None:
        return jsonify ({"message":"title or money is NONE"}),400
    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return jsonify({"message": "Invalid amount"}), 400

    expense=Expense(user_id=user_id,title=title,amount=amount,category=category,description=description)
    try:
        
        db.session.add(expense)
        db.session.commit()
        cache_key=f"user:{user_id}:expenses"
        r.delete(cache_key)
        return jsonify({
            "message": "Expense added successfully",
            "expense_id": expense.id
        }), 201
    except Exception:
        db.session.rollback()
        return jsonify({"message": "Failed to add expense"}),500


@app.get("/expenses")
@jwt_required()
def expense_get():
    # data=request.get_json()
    user_id=int(get_jwt_identity())
    cache_key=f"user:{user_id}:expenses"
    
    result=[]
    cached_data=r.get(cache_key)
    if cached_data:
         return jsonify({
            "expenses": json.loads(cached_data)
        }), 200
    expenses=Expense.query.filter_by(user_id=user_id).all()
    for expense in expenses:
        result.append({
                "id": expense.id,
                "title": expense.title,
                "amount": expense.amount,
                "category": expense.category,
                "description": expense.description
            })
    r.setex(
        cache_key,
        60,
        json.dumps(result)
    )
    return jsonify({"expenses": result}), 200


@app.put("/expenses/<int:expense_id>")
@jwt_required()
def update(expense_id):
    data = request.get_json()
    if not data:
        return jsonify({"message": "JSON data required"}), 400
    user_id = int(get_jwt_identity())
    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=user_id
    ).first()
    if not expense:
        return jsonify({"message": "Expense not found"}), 404
    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return jsonify({"message": "Invalid title"}), 400
        expense.title = data["title"].strip()
    if "amount" in data:
        amount = data["amount"]
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            return jsonify({"message": "Invalid amount"}), 400
        expense.amount = amount
    if "category" in data:
        expense.category = data["category"]
    if "description" in data:
        expense.description = data["description"]
    try:
        db.session.commit()
        cache_key=f"user:{user_id}:expenses"
        r.delete(cache_key)
        return jsonify({
            "message": "Expense updated successfully"
        }), 200
    except Exception:
        db.session.rollback()
        return jsonify({"message": "Update failed"}),500
    


@app.delete("/expenses/<int:expense_id>")
@jwt_required()
def delete(expense_id):
    user_id = int(get_jwt_identity())
    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=user_id
    ).first()
    if not expense:
        return jsonify({"message": "Expense not found"}), 404
    try:
        db.session.delete(expense)
        db.session.commit()
        cache_key = f"user:{user_id}:expenses"
        r.delete(cache_key)
        return jsonify({
            "message": "Expense deleted successfully"
        }), 200
    except Exception:
        db.session.rollback()
        return jsonify({"message": "Delete failed"}), 500



with app.app_context():
    db.create_all()
if __name__=="__main__":
    app.run(debug=True)