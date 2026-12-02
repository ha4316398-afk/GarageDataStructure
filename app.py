from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Manufacturer buckets
cars = {
    'BMW': [],
    'Kia': [],
    'Ford': [],
    'Toyota': [],
    'Audi': [],
    'Mercedes': [],
    'Volkswagen': [],
    'Honda': [],
    'Other': [],
}

suggestions = {
    'Engine misfire': 'Check spark plugs, ignition coils and fault codes.',
    'Car not starting': 'Check battery, starter circuit and fault codes.',
    'Overheating': 'Stop driving. When cold, check coolant level and leaks.',
    'Brake problem': 'Do not drive until brakes have been inspected.',
    'Battery problem': 'Test battery condition and charging system.',
    'Other': 'Inspect the vehicle and carry out diagnostic tests.'
}

# Search only the selected manufacturer's bucket.
def search_car(brand, reg):
    if brand not in cars:
        return None
    for car in cars[brand]:
        if car['reg'] == reg:
            return car
    return None

# Check all buckets to prevent duplicate registrations.
def check_duplicate(reg):
    for brand in cars:
        if search_car(brand, reg):
            return True
    return False

# Bubble sort each manufacturer bucket by registration.
def sort_cars():
    for brand in cars:
        bucket = cars[brand]
        for i in range(len(bucket)):
            for j in range(len(bucket) - i - 1):
                if bucket[j]['reg'] > bucket[j + 1]['reg']:
                    bucket[j], bucket[j + 1] = bucket[j + 1], bucket[j]

def read_cost(value):
    cost = Decimal(value)
    if not cost.is_finite() or cost < 0 or cost > 1000000:
        raise ValueError('Invalid cost')
    if cost != cost.quantize(Decimal('0.01')):
        raise ValueError('Use no more than two decimal places')
    return cost

@app.route('/')
def home():
    message = request.args.get('message', '')
    brand = request.args.get('brand', '')
    reg = request.args.get('search', '').replace(' ', '').upper()
    results = cars
    if reg:
        car = search_car(brand, reg)
        if car:
            results = {brand: [car]}
        else:
            results = {}
            message = 'Car not found.'
    return render_template('index.html', cars=results, brands=cars.keys(),
                           problems=suggestions, message=message)
    
@app.route('/add', methods=['POST'])
def add_car():
    brand = request.form.get('brand', '')
    reg = request.form.get('reg', '').replace(' ', '').upper()
    model = request.form.get('model', '').strip()
    problem = request.form.get('problem', '')
    if not reg or not reg.isalnum() or not model:
        return redirect(url_for('home', message='Enter valid car details.'))
    if brand not in cars:
        return redirect(url_for('home', message='Select a valid manufacturer.'))
    if problem not in suggestions:
        return redirect(url_for('home', message='Select a valid problem.'))
    if check_duplicate(reg):
        return redirect(url_for('home', message='Car already exists.'))
    try:
        parts = read_cost(request.form.get('parts', ''))
        labour = read_cost(request.form.get('labour', ''))
    except (InvalidOperation, ValueError):
        return redirect(url_for('home', message='Enter valid non-negative costs with up to two decimal places.'))
    car = {'reg': reg, 'model': model, 'problem': problem,
           'suggestion': suggestions[problem], 'status': 'Pending'}
    car['parts'] = f'{parts:.2f}'
    car['labour'] = f'{labour:.2f}'
    car['total'] = f'{parts + labour:.2f}'
    cars[brand].append(car)
    return redirect(url_for('home', message='Car added successfully.'))

@app.route('/complete/<brand>/<reg>', methods=['POST'])
def complete_car(brand, reg):
    car = search_car(brand, reg)
    if not car:
        return redirect(url_for('home', message='Car not found.'))
    car['status'] = 'Completed'
    return redirect(url_for('home', message='Repair completed.'))

@app.route('/delete/<brand>/<reg>', methods=['POST'])
def delete_car(brand, reg):
    car = search_car(brand, reg)
    if not car:
        return redirect(url_for('home', message='Car not found.'))
    cars[brand].remove(car)
    return redirect(url_for('home', message='Car deleted.'))

@app.route('/sort', methods=['POST'])
def sort():
    sort_cars()
    return redirect(url_for('home', message='Cars sorted successfully.'))

if __name__ == '__main__':
    app.run()
