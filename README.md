# Credit Approval System 🚀

A Django REST Framework project for credit approval, loan management, and eligibility checking, with background data import using Celery.

## 📦 Features
- Register new customers
- Check loan eligibility
- Create new loans
- View loan details
- View all loans for a customer
- Import customer and loan data from Excel using Celery
- Fully dockerized (PostgreSQL, Redis, Celery)

---

## 🏁 Quick Start

1. **Build and start all services:**
   ```bash
   cd credit_approval
   docker-compose up -d
   ```
2. **Import data (in another terminal):**
   ```bash
   docker-compose exec web python manage.py start_import
   ```
3. **Access the app:**
   - API: http://localhost:8000
   - Admin: http://localhost:8000/admin

---

## 🔗 API Endpoints

### 1. `/register` (POST)
Register a new customer.
- **Request:**
  ```json
  {
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "phone_number": "1234567890",
    "monthly_income": 50000
  }
  ```
- **Response:**
  ```json
  {
    "customer_id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "phone_number": "1234567890",
    "monthly_income": 50000,
    "approved_limit": 1800000,
    "name": "John Doe"
  }
  ```

### 2. `/check-eligibility` (POST)
Check if a customer is eligible for a loan.
- **Request:**
  ```json
  {
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12.0,
    "tenure": 12
  }
  ```
- **Response:**
  ```json
  {
    "customer_id": 1,
    "approval": true,
    "interest_rate": 12.0,
    "corrected_interest_rate": 12.0,
    "tenure": 12,
    "monthly_installment": 9000
  }
  ```

### 3. `/create-loan` (POST)
Create a new loan for a customer.
- **Request:**
  ```json
  {
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12.0,
    "tenure": 12
  }
  ```
- **Response:**
  ```json
  {
    "loan_id": 1,
    "customer_id": 1,
    "loan_approved": true,
    "message": "Loan approved and created.",
    "interest_rate": 12.0,
    "monthly_installment": 9000,
    "tenure": 12
  }
  ```

### 4. `/view-loan/<loan_id>` (GET)
View details of a specific loan.
- **Response:**
  ```json
  {
    "loan_id": 1,
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12.0,
    "monthly_installment": 9000,
    "tenure": 12,
    "emis_paid_on_time": 0,
    "start_date": "2024-07-01",
    "end_date": "2025-07-01"
  }
  ```

### 5. `/view-loans/<customer_id>` (GET)
View all loans for a customer.
- **Response:**
  ```json
  [
    {
      "loan_id": 1,
      "customer_id": 1,
      "loan_amount": 100000,
      "interest_rate": 12.0,
      "monthly_installment": 9000,
      "tenure": 12,
      "emis_paid_on_time": 0,
      "start_date": "2024-07-01",
      "end_date": "2025-07-01"
    },
    ...
  ]
  ```

---

## ⚙️ Background Data Import (Celery)
- Customer and loan data from Excel is imported using Celery tasks.
- To trigger import:
  ```bash
  docker-compose exec web python manage.py start_import
  ```
- Celery worker must be running (it is started by docker-compose).

---

## 🐳 Docker Usage
- All services (web, db, redis, celery) are started with:
  ```bash
  docker-compose up -d
  ```
- To stop:
  ```bash
  docker-compose down
  ```

---

## 📝 Notes
- All model and serializer field names match the Excel headers for seamless import.
- All endpoints are tested and working.
- Celery background import is functional.
- For any issues, check logs with:
  ```bash
  docker-compose logs -f
  ```

---

## 👨‍💻 Assignment Guidelines
- Code is organized and commented.
- All requirements are met.
- Submit your GitHub repo link as instructed.