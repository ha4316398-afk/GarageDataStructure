
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Separate bucket for each manufacturer (that )
cars = {
    "BMW": [],
    "Kia": [],
    "Ford": [],
    "Toyota": [],
    "Audi": [],
    "Mercedes": [],
    "Volkswagen": [],
    "Honda": [],
    "Other": []
}

# Dictionary for problems and suggestions
suggestions = {
    "Engine misfire": "Check spark plugs, ignition coils and fault codes.",
    "Car not starting": "Check battery, starter circuit and fault codes.",
    "Overheating": "Stop driving. When cold, check coolant level and leaks.",
    "Brake problem": "Do not drive until brakes have been inspected.",
    "Battery problem": "Test battery condition and charging system.",
    "Other": "Inspect the vehicle and carry out diagnostic tests."
}

# Search inside the selected bucket
def search_car(brand, reg):

    if brand not in cars:
        return None

    for car in cars[brand]:
        if car["reg"] == reg:
            return car

    return None

# Check duplicate registrations in all buckets
def check_duplicate(reg):

    for brand in cars:
        if search_car(brand, reg):
            return True

    return False

# Bubble sort inside each bucket
def sort_cars():

    for brand in cars:

        bucket = cars[brand]
        n = len(bucket)

        for i in range(n):
            for j in range(n - i - 1):

                if bucket[j]["reg"] > bucket[j + 1]["reg"]:

                    temp = bucket[j]
                    bucket[j] = bucket[j + 1]
                    bucket[j + 1] = temp

# Main website page
@app.route("/")
def home():

    message = request.args.get("message", "")
    brand = request.args.get("brand", "")
    reg = request.args.get("search", "").replace(" ", "").upper()

    results = cars

    if reg:

        car = search_car(brand, reg)

        if car:
            results = {brand: [car]}
        else:
            results = {}
            message = "Car not found."

    return render_template(
        "index.html",
        cars=results,
        brands=cars.keys(),
        problems=suggestions,
        message=message
    )

# Add a new car
@app.route("/add", methods=["POST"])
def add_car():

    brand = request.form.get("brand", "")
    reg = request.form.get("reg", "").replace(" ", "").upper()
    model = request.form.get("model", "").strip()
    problem = request.form.get("problem", "")

    if not reg or not reg.isalnum() or not model:
        return redirect(url_for("home", message="Enter valid car details."))

    if brand not in cars:
        return redirect(url_for("home", message="Select a valid manufacturer."))

    if problem not in suggestions:
        return redirect(url_for("home", message="Select a valid problem."))

    if check_duplicate(reg):
        return redirect(url_for("home", message="Car already exists."))

    car = {
        "reg": reg,
        "model": model,
        "problem": problem,
        "suggestion": suggestions[problem]
    }

    cars[brand].append(car)

    return redirect(url_for("home", message="Car added successfully."))

# Sort registration numbers
@app.route("/sort", methods=["POST"])
def sort():

    sort_cars()

    return redirect(url_for("home", message="Cars sorted successfully."))

if __name__ == "__main__":
    app.run()