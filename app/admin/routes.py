from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from data.flights_data import save_flight_data, delete_flight_data ,get_all_flights ,find_flight_by_code, search_flights, update_flights_datas
from data.users_data import save_user_data, find_user_by_email, delete_user_data, get_all_users
from ..routes import admin_required 

admin_bp = Blueprint('admin', __name__, template_folder='templates')

@admin_bp.route('/')
@admin_required
def admin_home():
    flights = get_all_flights()
    search_query = request.args.get('search', '').lower()
    
    if search_query:
        flights = {flight_id: flight for flight_id, flight in flights.items()
                   if search_query in flight['origin'].lower() or search_query in flight['destination'].lower()}
        
    return render_template('admin/flights.html', flights=flights)

@admin_bp.route('/add_flight', methods=['POST'])
@admin_required
def add_flight():
    flight_id = request.form.get('flight_id')
    origin = request.form.get('origin')
    destination = request.form.get('destination')
    airline_miles = request.form.get('airline_miles')
    plane_model = request.form.get('plane_model')
    price = request.form.get('price')
    available_seats = request.form.get('available_seats')

    if not all([flight_id, origin, destination, airline_miles, plane_model, price, available_seats]):
        flash('All fields are required!', 'danger')
        return redirect(url_for('admin.admin_home'))
    if find_flight_by_code(flight_id):
        flash('Flight ID already exists!', 'danger')
        return redirect(url_for('admin.admin_home'))
    else:
        save_flight_data(flight_id, origin, destination, airline_miles, plane_model, price, available_seats)
        flash('Flight added successfully!', 'success')

    return redirect(url_for('admin.admin_home'))   

@admin_bp.route('/delete_flight/<flight_id>')
@admin_required
def delete_flight(flight_id):
    if not find_flight_by_code(flight_id):
        flash(f'Flight {flight_id} not found', 'danger')
    else:
        delete_flight_data(flight_id)
        flash(f'Flight {flight_id} deleted successfully!', 'success')
    return redirect(url_for('admin.admin_home'))

@admin_bp.route('/users')
@admin_required
def admin_users():
    name = request.args.get('name')
    if name:
        users = search_users_by_name(name)
    else:
        users = get_all_users()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/add_user', methods=['POST'])
@admin_required
def add_user():
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')
    if not all([email, password, role]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('admin.admin_users'))
    if find_user_by_email(email):
        flash(f'User with email {email} already exists.', 'danger')
    else:
        save_user_data(email, password, role)
        flash(f'User {email} added successfully.', 'success')
    return redirect(url_for('admin.admin_users'))

@admin_bp.route('/delete_user/<email>')
@admin_required
def delete_user(email):
    if session.get('user') == email:
        flash('You cannot delete your own account.', 'danger')
    elif not find_user_by_email(email):
        flash(f'User {email} not found.', 'danger')
    else:
        delete_user_data(email)
        flash(f'User {email} deleted successfully.', 'success')
    
    return redirect(url_for('admin.admin_users'))

@admin_bp.route('/update_flight/<flight_id>', methods=['POST', 'GET'])
@admin_required
def update_flight(flight_id):
    origin = request.form.get('origin')
    destination = request.form.get('destination')
    airline_miles = request.form.get('airline_miles')
    plane_model = request.form.get('plane_model')
    price = request.form.get('price')
    available_seats = request.form.get('available_seats')

    if find_flight_by_code(flight_id):
        update_flights_datas(flight_id, 'origin', origin)
        update_flights_datas(flight_id, 'destination', destination)
        update_flights_datas(flight_id, 'airline_miles', airline_miles)
        update_flights_datas(flight_id, 'plane_model', plane_model)
        update_flights_datas(flight_id, 'price', price)
        update_flights_datas(flight_id, 'available_seats', available_seats)
        flash("Update successfully", 'success')
    else:
        flash("Flight don't exist", "danger")
    return redirect(url_for('admin.admin_home'))

@admin_bp.route('/download_report')
@admin_required
def download_report():
    from flask import Response
    
    users = get_all_users()
    flights = get_all_flights()
    
    # 1. Client with most miles
    max_miles = -1
    top_client = None
    
    # 2. Cities most traveled
    city_counts = {}
    
    # 3. Total value earned
    total_value = 0.0
    
    for email, user_data in users.items():
        if user_data.get('role') == 'admin':
            continue
            
        user_miles = 0
        booked_flights = user_data.get('booked_flights', [])
        
        for booked in booked_flights:
            # Sum miles for user
            miles = booked.get('miles', 0)
            user_miles += miles
            
            # Count cities
            flight_code = booked.get('code')
            if flight_code and flight_code in flights:
                flight = flights[flight_code]
                origin = flight['origin']
                dest = flight['destination']
                city_counts[origin] = city_counts.get(origin, 0) + 1
                city_counts[dest] = city_counts.get(dest, 0) + 1
                
                # Sum total value
                total_value += flight['price']
        
        if user_miles > max_miles:
            max_miles = user_miles
            top_client = f"{user_data.get('name', 'Unknown')} ({email})"

    # Sort cities by visits
    sorted_cities = sorted(city_counts.items(), key=lambda x: x[1], reverse=True)
    top_cities_str = "\n".join([f"   - {city}: {count} visits" for city, count in sorted_cities[:5]])

    report_content = f"""ADMIN REPORT - ED2FlightLines
================================

1. CLIENT WITH MOST MILES
   Name: {top_client if top_client else "N/A"}
   Total Miles: {max_miles if max_miles != -1 else 0}

2. TOP 5 MOST TRAVELED CITIES
{top_cities_str if sorted_cities else "   No travel data available."}

3. TOTAL VALUE EARNED
   Total Revenue: ${total_value:.2f}

================================
Generated automatically.
"""

    return Response(
        report_content,
        mimetype="text/plain",
        headers={"Content-disposition": "attachment; filename=admin_report.txt"}
    )