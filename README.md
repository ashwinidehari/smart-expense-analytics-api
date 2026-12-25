# Smart Expense & Analytics API

A secure RESTful backend API built with Python, FastAPI, SQLAlchemy, JWT Authentication, and Groq AI for personal expense tracking, category-wise analytics, and AI-driven saving insights.

## Live API Documentation
- Swagger UI: https://smart-expense-analytics-api.onrender.com/docs

## Key Features
- User Authentication & Security: Secure user signup with bcrypt password hashing and OAuth2 JWT token login.
- Relational Database: One-to-Many relationship between Users and Expenses using SQLAlchemy ORM with user-level authorization.
- Expense Management & Filtering: Add, view, paginate, and delete expenses with category filtering (Food, Travel, Study, etc.).
- Real-Time Analytics: SQL aggregation (SUM and GROUP BY) to calculate total spending and category breakdowns.
- AI Saving Tips: Integrates Groq AI to analyze user spending summaries and generate practical saving advice.

## Tech Stack
- Backend: Python, FastAPI, Uvicorn, Pydantic
- Database: SQLite, SQLAlchemy
- Security: OAuth2, JWT (python-jose), Passlib (bcrypt)
- AI & Cloud: Groq API, Render

## API Endpoints
- POST /signup - Register a new user
- POST /login - Authenticate user and generate JWT token
- GET /me - Get current logged-in user profile
- POST /expenses - Add a new expense
- GET /expenses - List user expenses with optional category filter
- GET /expenses/summary - Get total and category-wise spending summary
- GET /expenses/ai-insights - Get personalized AI money-saving tips
- DELETE /expenses/{expense_id} - Delete a specific expense
