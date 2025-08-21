E-Commerce REST API with Flask, MySQL, and JWT

==============================================



This is a full-featured E-commerce REST API built with Flask, MySQL, and JWT Authentication. 

It supports user registration/login, product management, order placement, order tracking, 

and payment handling for both admin and customer roles.



--------------------------------------------------



Features:

---------



\- User Registration \& Login with Password Hashing

\- Role-based Authentication (Admin/Customer)

\- JWT Token Handling for Secure Routes

\- Product CRUD Operations (Admin Only)

\- Product Listing (All Users)

\- Order Placement \& Tracking

\- Payment \& Cancellation Handling

\- MySQL Integration with flask\_mysqldb



--------------------------------------------------



Setup Instructions:

-------------------



1\. Clone the Repository:



&nbsp;   git clone <your-repo-url>

&nbsp;   cd <project-folder>



2\. (Optional) Create Virtual Environment:



&nbsp;   python -m venv venv

&nbsp;   source venv/bin/activate   # On Windows: venv\\Scripts\\activate



3\. Install Dependencies:



&nbsp;   pip install -r requirements.txt



4\. Setup MySQL:



&nbsp;   - Ensure MySQL is installed and running.

&nbsp;   - Create a database named `ecom` and import `mysql\_file.txt`:



&nbsp;   mysql -u root -p < mysql\_file.txt



5\. Run the Application:



&nbsp;   python app.py



&nbsp;   The app will run on http://0.0.0.0:5000



--------------------------------------------------



JWT Authentication:

-------------------



On successful login, a JWT token is returned. Include this token in the Authorization header:



&nbsp;   Authorization: Bearer <your\_token\_here>



--------------------------------------------------



API Endpoints:

--------------



| Method | Endpoint                 | Description                                | Access     |

|--------|--------------------------|--------------------------------------------|------------|

| POST   | /register                | Register a new user                        | Public     |

| POST   | /login                   | User login                                 | Public     |

| GET    | /users/<uid>             | View user info (Admin only)                | Admin      |

| GET    | /products                | List all products                          | All Users  |

| POST   | /products                | Add new product                            | Admin      |

| PUT    | /products/<pid>          | Update product info                        | Admin      |

| DELETE | /products/<pid>          | Delete product                             | Admin      |

| GET    | /products/<pid>          | Get product info                           | All Users  |

| POST   | /orders                  | Place new order                            | Logged In  |

| GET    | /orders/<oid>            | Track specific order                       | Admin/User |

| GET    | /users/<uid>/orders      | List all orders by user                    | Admin/User |

| PUT    | /orders/<oid>/pay        | Pay/Cancel order                           | Logged In  |



--------------------------------------------------



Roles:

------



\- \*\*Admin:\*\* Can view, add, update, delete products. Can view all users and all orders.

\- \*\*Customer:\*\* Can view products, place orders, and manage their own orders.



--------------------------------------------------



Sample Admin/User Setup:

------------------------



\- Register a user via `/register`

\- Then manually update their role in MySQL:



&nbsp;   UPDATE users SET role = 'admin' WHERE uid = 1;



--------------------------------------------------



License:

--------



This project is free to use for learning and development purposes.



--------------------------------------------------



Contributions:

--------------



Feel free to fork and create pull requests.





