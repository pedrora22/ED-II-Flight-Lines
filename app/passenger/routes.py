from flask import Blueprint, render_template, flash, request
from data.flights_data import get_all_flights, update_available_seats, find_flight_by_code, there_is_available_seats
from ..routes import login_required

passenger_bp = Blueprint('passenger', __name__, template_folder='templates')

@passenger_bp.route('/passenger')
@login_required
def passenger_home():
    flights = get_all_flights()
    search_query = request.args.get('search', '').lower()
    
    if search_query:
        flights = {flight_id: flight for flight_id, flight in flights.items()
                   if search_query in flight['origin'].lower() or search_query in flight['destination'].lower()}
    
    return render_template('passenger/pHome.html', flights=flights)

@passenger_bp.route('/passenger/profile')
@login_required
def profile():
    return render_template('passenger/profile.html')

@passenger_bp.route('/passenger/book_flight/<flight_id>')
@login_required
def book_flight(flight_id):
    if not there_is_available_seats(flight_id) or not find_flight_by_code(flight_id):
        flash('Flight not found or no available seats!', 'danger')
    else:
        update_available_seats(flight_id)
        flash('Flight booked successfully!', 'success')

    flights = get_all_flights()
    return render_template('passenger/pHome.html', flights=flights)