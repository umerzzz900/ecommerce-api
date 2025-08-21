# Packages To Import:

from flask import Flask , request , jsonify
from werkzeug.security import generate_password_hash , check_password_hash
from flask_mysqldb import MySQL
from flask_jwt_extended import JWTManager , create_access_token , jwt_required , get_jwt_identity , get_jwt
from datetime import timedelta

# Intialization:

app = Flask(__name__)
jwt = JWTManager(app)
mysql = MySQL(app)

# MYSQL CONFIG:

app.config["MYSQL_HOST"]="localhost"
app.config["MYSQL_USER"]="root"
app.config["MYSQL_PASSWORD"]=""
app.config["MYSQL_DB"]="ecom"

# JWT CONFIG:

app.config["JWT_SECRET_KEY"]="Server@06082006"
app.config["JWT_ACCESS_TOKEN_EXPIRES"]=timedelta(hours=1)

# Route For Registration Of Users:

@app.route("/register",methods=["POST"])
def create_user():
    data = request.get_json()
    username=data.get("uname")
    email=data.get("email")
    password=generate_password_hash(data.get("password"))
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (username,email,password) VALUES (%s,%s,%s)",(username,email,password))
    mysql.connection.commit()
    cur.close()
    return jsonify({"Msg":"User Registered"}),200

# Route For Login:

@app.route("/login",methods=["POST"])
def login_user():
    data = request.get_json()
    username=data.get("uname")
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s",(username,))
    row=cur.fetchone()
    cur.close()
    if not row:
        return jsonify ({"Error":"User Not Found !!"}),404
    
    if check_password_hash((row[3]),data.get("password")):
        token = create_access_token(identity=str(row[4]),additional_claims={"uid":str(row[0])})
        return jsonify({"Msg":f"Welcome Token:{token}"}),200
    
    return jsonify({"Error":"Invalid Password"}),401

# Admin Route To See All Users Indo:

@app.route("/users/<uid>",methods=["GET"])
@jwt_required()
def user_details(uid):
    user = get_jwt_identity()
    if user == "admin":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE uid = %s",uid,)
        row=cur.fetchone()
        cur.close
        return jsonify ({
                "User Details":{
                            "User Id": row[0],
                            "Username":row[1],
                            "Email Id":row[2],
                            "Role":row[4]
                            }
                        }),200
    return jsonify ({"Error":"Access Denied"}),401

#Route To Get Products For Both Admin And Customer.But Also Route For Adding products For Admin 

@app.route("/products",methods=["POST","GET"])
@jwt_required()

# Function To Add Product For Admin Only.

def add_product():
    user=get_jwt_identity()
    if request.method=="POST":
        if user == "admin":  
            data=request.get_json()
            name=data.get("name")
            price=data.get("price")
            stock=data.get("stock")
            cur = mysql.connection.cursor()
            cur.execute("INSERT INTO products (name,price,stock) VALUES (%s,%s,%s)",(name,price,stock))
            mysql.connection.commit()
            cur.close()
            return jsonify ({"Msg":"Product Added"}),200
        return jsonify ({"Error":"Unauthorized Access"}),401

# Function To See All Products:

    elif request.method=="GET":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM products")
        rows = cur.fetchall()
        cur.close()
        all = []
        for row in rows:
            prod={"Product Id":row[0],
                  "Product Name":row[1],
                  "Price":row[2],
                  "Available Stock":row[3]}
            all.append(prod)
        return jsonify ({"Products":{
            "":all
        }})

# Route To Update , Delete Products For Admins & To See Single Products By Product Pid For Bth Admin & Customers: 

@app.route("/products/<pid>",methods=["PUT","DELETE","GET"])
@jwt_required()

# Function To Update Existing Product (Admin Only):

def update_pid(pid):
    user = get_jwt_identity()
    if request.method == "PUT":
        if user == "admin":       
            data=request.get_json()
            name=data.get("name")
            price=data.get("price")
            stock=data.get("stock")
            cur = mysql.connection.cursor()
            cur.execute("UPDATE products SET name = %s , price = %s , stock = %s WHERE pid = %s",(name,price,stock,pid))    
            mysql.connection.commit()
            cur.close()
            return jsonify ({"Msg":"Updated Successfully"}),200
        return jsonify ({"Error":"Unauthorized Access"}),401

# Function To Delete Existing Product (Admin Only):

    elif request.method == "DELETE":
            if user == "admin":
                cur=mysql.connection.cursor()
                cur.execute("DELETE FROM products WHERE pid = %s",(pid,))
                mysql.connection.commit()
                cur.close()
                return jsonify({"Msg":"Deletion Succesfull"})
            return jsonify ({"Error":"Unauthorized Access"}),401

# Function To Get Single Product By PID (Admin & Customer Both):

    elif request.method=="GET":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM products WHERE pid = %s",(pid,))
        row = cur.fetchone()
        cur.close()
        return jsonify ({"Products":{
            "Product Id":row[0],
            "Product Name":row[1],
            "Price":row[2],
            "Available Stock":row[3]}
        })

# Route To Place Order:

@app.route("/orders", methods=["POST"])
@jwt_required()

def order():
    uid_raw = get_jwt()
    uid = uid_raw.get("uid")
    data = request.get_json()
    pid = data.get("pid")
    quantity = data.get("qty")

    if not pid or not quantity or quantity <= 0:
        return jsonify({"error": "Invalid product ID or quantity"}), 400
    else:
        cur = mysql.connection.cursor()
        cur.execute("SELECT stock FROM products WHERE pid = %s", (pid,))
        product = cur.fetchone()
    
        if not product:
            cur.close()
            return jsonify({"error": "Product not found"}), 404
        current_stock = product[0]

        if current_stock < quantity:
            cur.close()
            return jsonify({"error": "Insufficient stock"}), 400
        
        cur.execute("INSERT INTO orders (user_id) VALUES (%s)", (uid,))
        order_id = cur.lastrowid
        cur.execute("INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                    (order_id, pid, quantity))
        new_stock = current_stock - quantity
        cur.execute("UPDATE products SET stock = %s WHERE pid = %s", (new_stock, pid))
        mysql.connection.commit()
        cur.close()

        return jsonify({
            "Order Details": {
                "Order_id": order_id,
                "Product Id": pid,
                "Quantity": quantity
            }
        }), 201

# Route To Get Order By Order Id. Admin Can see Any Order By Order Id. But Customers Can See Order Booked By Customer Himself Only.

@app.route("/orders/<oid>",methods=["GET"])
@jwt_required()

def track_order(oid):
    user=get_jwt_identity()
    u_id=get_jwt()
    uid=u_id.get("uid")

    if user == "customer":
        cur=mysql.connection.cursor()
        cur.execute("SELECT * FROM orders WHERE oid = %s AND user_id = %s ",(oid,uid))
        row2 = cur.fetchone()

        if not row2:
            return jsonify ({"Error":"Order Not Found"}),404
        
        cur.execute("SELECT * FROM order_items WHERE order_id = %s",(oid,))
        row=cur.fetchone()
        cur.execute("SELECT * FROM products WHERE pid = %s",(row[2],))
        products = cur.fetchone()
        cur.close()

        return jsonify ({"Order Details":{
            "Product Name": products[1],
            "Product Id":row[2],
            "Order Id":row[1],
            "Quantity":row[3],
            "Payment Status":row2[2]
        }})
    elif user == "admin":
        cur=mysql.connection.cursor()
        cur.execute("SELECT * FROM orders WHERE oid = %s",(oid,))
        row2 = cur.fetchone()

        if not row2:
            return jsonify ({"Error":"Order Not Found"}),404
        cur.execute("SELECT * FROM order_items WHERE order_id = %s",(oid,))
        row=cur.fetchone()
        cur.execute("SELECT * FROM products WHERE pid = %s",(row[2],))
        products = cur.fetchone()
        cur.close()

        return jsonify ({"Order Details":{
            "Product Name": products[1],
            "Product Id":row[2],
            "Order Id":row[1],
            "User Id":row2[1],
            "Quantity":row[3],
            "Payment Status":row2[2],
            "Booked Date":row2[3],
        }})

# Route To Get All Orders Placed By User By User Id. User Can see His All Orders. But admin Can See Anyone's Order By Their User Id. 

@app.route("/users/<uid>/orders", methods=["GET"])
@jwt_required()
def trac_order(uid):
    user = get_jwt_identity()
    token_data = get_jwt()
    jwt_uid = token_data.get("uid")

    if user == "admin":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM orders WHERE user_id = %s", (uid,))
        order_rows = cur.fetchall()

        if not order_rows:
            cur.close()
            return jsonify({"Error": "User Has No Orders"}), 404

        full_data = []

        for order in order_rows:
            oid = order[0]
            order_data = {
                "Order Id": oid,
                "User Id": order[1],
                "Status": order[2],
                "Booked Date": order[3].strftime('%Y-%m-%d %H:%M:%S') if order[3] else None,
                "Items": []
            }

        
            cur.execute("SELECT * FROM order_items WHERE order_id = %s", (oid,))
            item_rows = cur.fetchall()

            for item in item_rows:
                pid = item[2]
                quantity = item[3]

                cur.execute("SELECT * FROM products WHERE pid = %s", (pid,))
                product = cur.fetchone()

                if product:
                    product_info = {
                        "Product Id": pid,
                        "Product Name": product[1],
                        "Price": float(product[2]),
                        "Quantity": quantity
                    }
                    order_data["Items"].append(product_info)

            full_data.append(order_data)

        cur.close()
        return jsonify({"Orders": full_data}), 200

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE user_id = %s", (jwt_uid,))
    order_rows = cur.fetchall()

    if not order_rows:
        cur.close()
        return jsonify({"Error": "User Has No Orders"}), 404

    full_data = []

    for order in order_rows:
        oid = order[0]
        order_data = {
            "Order Id": oid,
            "User Id": order[1],
            "Status": order[2],
            "Booked Date": order[3].strftime('%Y-%m-%d %H:%M:%S') if order[3] else None,
            "Items": []
        }

        cur.execute("SELECT * FROM order_items WHERE order_id = %s", (oid,))
        item_rows = cur.fetchall()

        for item in item_rows:
            pid = item[2]
            quantity = item[3]

            cur.execute("SELECT * FROM products WHERE pid = %s", (pid,))
            product = cur.fetchone()

            if product:
                product_info = {
                    "Product Id": pid,
                    "Product Name": product[1],
                    "Price": float(product[2]),
                    "Quantity": quantity
                }
                order_data["Items"].append(product_info)

        full_data.append(order_data)

    cur.close()
    return jsonify({"Orders": full_data}), 200
    
# Route For Users To Pay For Their Order By Order Id:

@app.route("/orders/<oid>/pay",methods=["PUT"])
@jwt_required()

def payment(oid):
    dtls = get_jwt()
    uid = dtls.get("uid")
    data = request.get_json()
    pay = data.get("payment")

    if pay == "paid":
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM orders WHERE oid = %s",(oid,))
        row = cur.fetchone()

        if not row:
            return jsonify ({"Msg":"Order Not Found"}),404
        
        elif row[2] == "cancelled":
            return jsonify ({"Error":"Order Already cancelled/ Place New Order"}) 
        
        cur.execute("UPDATE orders SET status = %s WHERE oid = %s AND user_id = %s",(pay,oid,uid))
        mysql.connection.commit()

        if cur.rowcount == 0:
            cur.close()
            return jsonify({"Msg": "Payment not completed - order not found or already paid"}), 400
        cur.close()
        return jsonify ({"Msg":"Payment Completed"})
    
    elif pay == "cancelled":
        cur = mysql.connection.cursor()
        cur.execute("UPDATE orders SET status = %s WHERE oid = %s AND user_id = %s",(pay,oid,uid))
        mysql.connection.commit()

        if cur.rowcount == 0:
            return jsonify({"Msg": "Order not cancelled - order not found or already cancelled"}), 400
        cur.close()
        return jsonify ({"Msg":"Order Cancelled"})
    
    else:
        return jsonify ({"Error":"Payment can either be paid or cancelled"})
    
if __name__ == "__main__":
    app.run(host="0.0.0.0",debug=True)

else:
    print("Run From main.py File")