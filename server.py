from flask import Flask, render_template, request, session, redirect, jsonify
import requests


app = Flask(__name__)
app.secret_key = "cohort-61"


@app.get("/")
@app.get("/home")
@app.get("/index")
def home():
    if 'user_id' in session:
        # User is logged in - show dashboard
        user_id = session["user_id"]
        username = session["username"]
        
        try:
            response = requests.get(f"http://127.0.0.1:5000/api/expenses?user_id={user_id}")
            
            if response.status_code == 200:
                expenses = response.json()
                return render_template("dashboard.html", expenses=expenses, username=username)
            else:
                expenses = {"success": True, "data": []}
                return render_template("dashboard.html", expenses=expenses, username=username)
                
        except Exception as e:
            print(f"Error fetching expenses: {e}")
            expenses = {"success": True, "data": []}
            return render_template("dashboard.html", expenses=expenses, username=username)
    else:
        # User is not logged in - show landing page
        return render_template('landing.html')
    

@app.get("/about")
def about():
    return render_template("about.html") 


@app.get("/contact")
def contact():
    author = "Micah"
    return render_template("contact.html", author=author)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")

        response = requests.post("http://127.0.0.1:5000/api/login", json={"username": username, "password": password})
        
        if response.status_code == 200:
            data = response.json()
            session["user_id"] = data["data"]["id"]
            session["username"] = data["data"]["username"]
            return redirect("home")
        else:
            return render_template("login.html", error="Invalid credentials. Please try again.")


@app.get("/test-modal")
def test_modal():
    return render_template("test_modal.html")


@app.get('/logout')
def logout():
    session.clear()
    return redirect("home")


@app.route("/add-expense", methods=["POST"])
def add_expense():
    if 'user_id' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    try:
        title = request.form.get("title")
        description = request.form.get("description")
        amount = request.form.get("amount")
        category = request.form.get("category")
        user_id = session["user_id"]
        
        print(f"Adding expense: title={title}, desc={description}, amount={amount}, category={category}, user_id={user_id}")
        
        # Validate required fields
        if not all([title, description, amount, category]):
            print("Missing required fields")
            return jsonify({"error": "Missing required fields"}), 400
        
        # Send to API
        response = requests.post("http://127.0.0.1:5000/api/expenses", json={
            "title": title,
            "description": description,
            "amount": amount,
            "category": category,
            "user_id": user_id
        })
        
        print(f"API Response Status: {response.status_code}")
        print(f"API Response Body: {response.text}")
        
        if response.status_code == 201:
            return jsonify({"success": True}), 201
        else:
            return jsonify({"error": "Failed to create expense"}), 400
        
    except Exception as e:
        print(f"Error adding expense: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/delete-expense/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    if 'user_id' not in session:
        return redirect("/login")
    
    try:
        response = requests.delete(f"http://127.0.0.1:5000/api/expenses/{expense_id}")
        print(f"Delete expense response: {response.status_code}")
        if response.status_code == 200:
            print(f"Successfully deleted expense {expense_id}")
        else:
            print(f"Failed to delete expense. Status: {response.status_code}")
    except Exception as e:
        print(f"Error deleting expense: {e}")
    
    return redirect("/")
    

if __name__ == "__main__":
    app.run(debug=True, port=5001)