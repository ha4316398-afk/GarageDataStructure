from flask import Flask, render_template, request, redirect, url_for
from decimal import Decimal, InvalidOperation
import json
import copy
from pathlib import Path
from werkzeug.exceptions import HTTPException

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

file_name = Path(__file__).with_name('cars.json')
storage_error = ''

# Load the saved manufacturer buckets.
def load_cars():
    if not file_name.exists():
        return
    with open(file_name, encoding='utf-8') as file:
        saved = json.load(file)
    if not isinstance(saved, dict) or set(saved) != set(cars):
        raise ValueError('Invalid manufacturer buckets')
    seen = set()
    for bucket in saved.values():
        if not isinstance(bucket, list):
            raise ValueError('Invalid bucket')
        for car in bucket:
            required = ['reg', 'model', 'problem', 'suggestion', 'status', 'parts', 'labour', 'total']
            if not isinstance(car, dict) or any(not isinstance(car.get(key), str) for key in required):
                raise ValueError('Invalid car record')
            if not car['reg'].isalnum() or car['reg'] != car['reg'].upper() or car['reg'] in seen:
                raise ValueError('Invalid or duplicate registration')
            if car['status'] not in ['Pending', 'Completed'] or car['problem'] not in suggestions:
                raise ValueError('Invalid repair record')
            if read_cost(car['parts']) + read_cost(car['labour']) != Decimal(car['total']):
                raise ValueError('Invalid total')
            seen.add(car['reg'])
    cars.update(saved)

try:
    load_cars()
except (OSError, ValueError, InvalidOperation):
    storage_error = 'Cannot read cars.json. Restore the file and restart. No records will be overwritten.'

# Save to a temporary file first to protect existing records.
def save_changes(previous_cars, message):
    try:
        temporary_file = file_name.with_suffix('.tmp')
        with open(temporary_file, 'w', encoding='utf-8') as file:
            json.dump(cars, file, indent=4)
        temporary_file.replace(file_name)
    except OSError:
        cars.clear()
        cars.update(previous_cars)
        return redirect(url_for('home', message='Could not save records. No changes saved.'))
    return redirect(url_for('home', message=message))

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
    if storage_error:
        message = storage_error
    return render_template('index.html', cars=results, brands=cars.keys(),
                           problems=suggestions, message=message)

@app.route('/add', methods=['POST'])
def add_car():
    if storage_error:
        return redirect(url_for('home'))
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
    previous_cars = copy.deepcopy(cars)
    cars[brand].append(car)
    return save_changes(previous_cars, 'Car added successfully.')

@app.route('/complete/<brand>/<reg>', methods=['POST'])
def complete_car(brand, reg):
    if storage_error:
        return redirect(url_for('home'))
    car = search_car(brand, reg)
    if not car:
        return redirect(url_for('home', message='Car not found.'))
    previous_cars = copy.deepcopy(cars)
    car['status'] = 'Completed'
    return save_changes(previous_cars, 'Repair completed.')

@app.route('/delete/<brand>/<reg>', methods=['POST'])
def delete_car(brand, reg):
    if storage_error:
        return redirect(url_for('home'))
    car = search_car(brand, reg)
    if not car:
        return redirect(url_for('home', message='Car not found.'))
    previous_cars = copy.deepcopy(cars)
    cars[brand].remove(car)
    return save_changes(previous_cars, 'Car deleted.')

@app.route('/sort', methods=['POST'])
def sort():
    if storage_error:
        return redirect(url_for('home'))
    previous_cars = copy.deepcopy(cars)
    sort_cars()
    return save_changes(previous_cars, 'Cars sorted successfully.')

@app.errorhandler(HTTPException)
def http_error(error):
    return render_template('error.html', message=error.description), error.code

@app.errorhandler(Exception)
def unexpected_error(error):
    app.logger.exception('Unexpected error')
    return render_template('error.html', message='Something went wrong. Check the Python terminal.'), 500

if __name__ == '__main__':
    app.run()
