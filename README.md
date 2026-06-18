# FlavorVault

FlavorVault is a recipe management web application built with Python and FastAPI. It allows users to create, organize, and share their favorite recipes with features including user authentication, recipe categorization, and a clean server-rendered interface.

## Tech Stack

- **Backend:** Python 3.12, FastAPI
- **Database:** SQLite with SQLAlchemy 2.0 (async via aiosqlite)
- **Templating:** Jinja2
- **Authentication:** JWT (python-jose) with passlib + bcrypt password hashing
- **Validation:** Pydantic v2

## Prerequisites

- Python 3.12 or higher
- pip

## Setup Instructions

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd flavorvault
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv .venv
   # On macOS/Linux
   source .venv/bin/activate
   # On Windows
   .venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and update `SECRET_KEY` with a strong, random value for production use.

5. **Run the application:**

   ```bash
   python main.py
   ```

   The application will start on `http://localhost:8000`.

## Project Structure

```
flavorvault/
├── app/
│   ├── core/           # Config, database, security
│   ├── models/         # SQLAlchemy ORM models
│   ├── schemas/        # Pydantic request/response schemas
│   ├── services/       # Business logic
│   ├── routers/        # API route handlers
│   ├── templates/      # Jinja2 HTML templates
│   └── main.py         # FastAPI application entry point
├── static/             # Static assets (CSS, JS, images)
├── requirements.txt    # Pinned Python dependencies
├── .env.example        # Environment variable template
├── vercel.json         # Vercel deployment configuration
└── README.md           # This file
```

## Deployment

The project includes a `vercel.json` for deployment to Vercel. All requests are routed through the FastAPI application, with static files served directly.

## License

This project is **private and proprietary**. All rights reserved. Unauthorized copying, distribution, or modification of this project is strictly prohibited.
