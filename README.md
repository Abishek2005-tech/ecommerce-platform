# E THRIFT | A Full-Stack E-Commerce Platform 🛍️

<p align="center">
  <em>A modern online marketplace for pre-loved clothing, built with Python and Flask.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/Flask-2.3-hotpink.svg" alt="Flask Version">
  <img src="https://img.shields.io/badge/Database-MySQL-orange.svg" alt="Database">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
</p>

---

## About The Project

E THRIFT is a feature-rich e-commerce web application designed to simulate a complete online retail experience. The project promotes sustainable fashion by providing a platform for buying thrifted apparel. It features a secure user authentication system, a dynamic product catalog managed by an admin, a fully functional shopping cart, a simulated checkout process, and downloadable PDF invoices for completed orders.


---

## ✨ Key Features

- **Secure User Authentication:** Signup, Login, and Logout functionality with password hashing.
- **Dynamic Product Catalog:** Browse and filter products by category.
- **Shopping Cart System:** Add, remove, and view items before checkout.
- **Simulated Checkout Flow:** Multi-option payment selection and order placement.
- **Order History:** Users can view their past orders and download PDF invoices.
- **Admin Control Panel:** Role-based access for managing the product inventory (Add/Delete products).

---

## 🛠️ Built With

This project was built using the following technologies:

| Category      | Technology                                    |
|---------------|-----------------------------------------------|
| **Backend** | Python, Flask, Flask-MySQLdb, Flask-Bcrypt    |
| **Frontend** | HTML5, CSS3, JavaScript, Jinja2, Bootstrap 5  |
| **Database** | MySQL                                         |
| **Utilities** | FPDF, PyYAML                                  |

---

## 🚀 Getting Started

Follow these instructions to get a copy of the project up and running on your local machine.

### Prerequisites
- Python 3.8 or higher
- MySQL Server

### Installation & Setup

1.  **Clone the Repository**
    ```sh
    git clone [https://github.com/your-username/e-thrift.git](https://github.com/your-username/e-thrift.git)
    cd e-thrift
    ```

2.  **Set Up a Virtual Environment**
    ```sh
    # Windows
    python -m venv venv && .\venv\Scripts\activate
    # macOS / Linux
    python3 -m venv venv && source venv/bin/activate
    ```

3.  **Install Dependencies**
    *(Ensure you have a `requirements.txt` file by running `pip freeze > requirements.txt` if one doesn't exist)*
    ```sh
    pip install -r requirements.txt
    ```

4.  **Configure the Database**
    - Start your MySQL server.
    - Create a new database named `ethrift_db`.
    - Import the `database.sql` file to set up the tables and sample data.

5.  **Set Up Environment Variables**
    - Create a `db.yaml` file in the root directory.
    - Add your database credentials:
      ```yaml
      mysql_host: 'localhost'
      mysql_user: 'root'
      mysql_password: 'your_password' # Use '' for no password
      mysql_db: 'ethrift_db'
      ```

6.  **Run the Application**
    ```sh
    python app.py
    ```
    The site will be live at `http://127.0.0.1:5000`.

### Default Admin Credentials
- **Email:** `admin@ethrift.com`
- **Password:** `admin123`

---

## ⚡ Premium Support & Guided Setup

For a small fee, I offer a one-on-one guided session to install, configure, and run this project on your machine, including troubleshooting any local environment issues.

- **Fee:** **₹300 INR** / ~$3.60 USD
- **Contact:** To schedule a session, please reach out to me at `[kbabishek042@gmail.com]` or connect on `[https://www.linkedin.com/in/abishek-k-b-329799315/]`.

---

## 📄 License
This project is distributed under the MIT License. See `LICENSE` for more information.

