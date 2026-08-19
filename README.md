# 💰 Expense Budget Tracker

A full-stack personal finance management application built with **Python, Flask, MySQL, HTML, CSS, and JavaScript**.

It helps users manage income and expenses, set monthly budgets, analyze spending, filter transactions, and export financial data.

---

## 🚀 Features

- User registration, login, and logout
- Secure password hashing and sessions
- Add, edit, and delete transactions
- Income, expense, balance, and savings-rate tracking
- Expense category analytics
- Monthly income vs expense chart
- Monthly budget tracking and alerts
- Transaction search and filtering
- CSV export
- User-specific financial data

---

## 🛠️ Technologies

**Backend:** Python, Flask, Flask-SQLAlchemy, PyMySQL

**Frontend:** HTML5, CSS3, JavaScript, Chart.js

**Database:** MySQL

**Security & Configuration:** Werkzeug, Flask Sessions, python-dotenv

---

## 🗄️ Database Design

The application uses four main MySQL tables:

- **Users** – stores account information
- **Categories** – stores income and expense categories
- **Transactions** – stores financial transactions
- **Budgets** – stores monthly spending limits

### Relationships

```text
Users → Transactions
Users → Budgets
Categories → Transactions
Categories → Budgets


```markdown
### Relationships

```text
Users → Transactions
Users → Budgets
Categories → Transactions
Categories → Budgets
```