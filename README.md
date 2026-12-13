# Flask-Expense-Tracker-API-with-JWT-Authentication-SQLAlchemy-and-Redis
💰 Flask Expense Tracker API

A RESTful Expense Tracker API built using Python, Flask, Flask-SQLAlchemy, JWT Authentication, and Redis.

This project allows users to register, log in, and securely manage their personal expenses through authenticated API endpoints.

🚀 Features
User registration and login
Password hashing using Werkzeug
JWT-based authentication
Add new expenses
Retrieve user-specific expenses
Update existing expenses
Delete expenses
Redis caching for expense retrieval
Cache invalidation after adding, updating, or deleting expenses
SQLAlchemy ORM for database operations
User-specific expense authorization
Automated API testing using Pytest
🛠️ Tech Stack
Technology	Purpose
Python	Backend programming
Flask	REST API framework
Flask-SQLAlchemy	Database ORM
SQLite / PostgreSQL	Database
Flask-JWT-Extended	JWT authentication
Redis	Caching
Werkzeug	Password hashing
Pytest	Automated testing
Gunicorn	Production WSGI server
📁 Project Structure
text
expense-tracker/
│
├── main.py
├── requirements.txt
├── .gitignore
├── README.md
│
└── tests/
    ├── conftest.py
    └── test_expenses.py

⚙️ Installation and Setup
1. Clone the repository
bash
git clone https://github.com/ujwal-kashyap/Flask-Expense-Tracker-API-with-JWT-Authentication-SQLAlchemy-and-Redis.git

2. Navigate to the project
bash
cd Flask-Expense-Tracker-API-with-JWT-Authentication-SQLAlchemy-and-Redis

3. Create a virtual environment
bash
python -m venv venv


Activate it:

Linux / WSL

bash
source venv/bin/activate


Windows

bash
venv\Scripts\activate

4. Install dependencies
bash
pip install -r requirements.txt

5. Configure environment variables

Create a .env file:

env
JWT_SECRET_KEY=your-secure-secret-key
DATABASE_URL=sqlite:///expense_tracker.db


Make sure Redis is running locally.
6. Run the application
bash
python main.py
API will be available at:
text
http://127.0.0.1:5000
🔐 API Endpoints
Method	Endpoint	Description	Authentication
POST	/register	Register a user	No
POST	/login	Login and receive JWT	No
GET	/redis-test	Test Redis connection	No
POST	/expenses	Add an expense	Yes
GET	/expenses	Get all user expenses	Yes
PUT	/expenses/<id>	Update an expense	Yes
DELETE	/expenses/<id>	Delete an expense	Yes
📝 API Usage Examples
1. Register

POST /register

json
{
    "username": "ujwal",
    "email": "ujwal@example.com",
    "password": "password123"
}

2. Login

POST /login

json
{
    "email": "ujwal@example.com",
    "password": "password123"
}


Returns an access token.

3. Add Expense

POST /expenses

Authorization:

text
Bearer YOUR_ACCESS_TOKEN


Request:
json
{
    "title": "Lunch",
    "amount": 250,
    "category": "Food",
    "description": "Lunch expense"
}
4. Get Expenses
GET /expenses
Requires JWT authentication.
5. Update Expense

PUT /expenses/1

json
{
    "amount": 300
}

6. Delete Expense

DELETE /expenses/1

Requires JWT authentication.

⚡ Redis Caching

Redis is used to cache expense retrieval results.

Cache expiration: 60 seconds.
Cached results are returned when available.
Cache is invalidated after adding, updating, or deleting expenses.
Each user's expenses are cached separately.
🧪 Testing

Automated tests are written using Pytest.

Run the test suite:
bash
python -m pytest -v
Test Coverage
User registration
User login
Adding expenses
Retrieving expenses
Updating expenses
Deleting expenses
Unauthorized access
Latest local test result: 7 passed.

🔒 Security
Passwords are stored as hashes.
JWT authentication protects expense endpoints.
Users can access and modify only their own expenses.
Sensitive environment variables are excluded from Git.

🚀 Live Deployment
Base URL: https://flask-expense-tracker-api-with-jwt.onrender.com
☁️ Deployment Configuration
The application is deployed using Render.
Hosting: Render Web Service
Production server: Gunicorn
Redis: Render Key Value
Environment variables: Configured through Render Dashboard
⚡ Redis Caching Workflow
Check Redis for the user's cached expenses.
If cached data exists, return it.
Otherwise, fetch expenses from the database.
Store the result in Redis with a 60-second expiration.
Invalidate the cache whenever an expense is added, updated, or deleted.
📌 Project Highlights
RESTful API development.
JWT-based authentication and authorization.
One-to-many relationships using SQLAlchemy.
Redis caching and cache invalidation.
Automated testing using Pytest.
Cloud deployment using Render.


👨‍💻 Author
Ujwal Kashyap

GitHub: @ujwal-kashyap

⭐ If you find this project useful, consider giving it a star!
