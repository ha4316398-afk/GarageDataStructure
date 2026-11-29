from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
cars = []

@app.route('/')
def home():
    results = cars
    message = request.args.get('message', '')
    return render_template('index.html', cars=results, message=message)
# A dictionary stores possible checks for each problem.
suggestions = {
    'Engine misfire': 'Check spark plugs, ignition coils and fault codes.',
    'Car not starting': 'Check battery, starter circuit and fault codes.',
    'Overheating': 'Stop driving. When cold, check coolant level and leaks.',
    'Brake problem': 'Do not drive until brakes have been inspected.',
    'Battery problem': 'Test battery condition and charging system.',
    'Other': 'Inspect the vehicle and carry out diagnostic tests.'
}

@app.route('/add', methods=['POST'])
def add_car():
    reg = request.form.get('reg', '').replace(' ', '').upper()
    model = request.form.get('model', '').strip()
    problem = request.form.get('problem', '').strip()
    if not reg or not reg.isalnum() or not model or not problem:
        return redirect(url_for('home', message='Enter valid car details.'))
    cars.append({'reg': reg, 'model': model, 'problem': problem})
    return redirect(url_for('home', message='Car added successfully.'))

if __name__ == '__main__':
    app.run()
