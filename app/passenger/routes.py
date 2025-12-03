import uuid
from flask import Blueprint, render_template, flash, request, session, redirect, url_for
from data.flights_data import get_all_flights, update_available_seats, find_flight_by_code, there_is_available_seats, build_flight_graph, search_flights, get_city_coordinates
from data.users_data import add_booked_flight, find_user_by_email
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

@passenger_bp.route('/passenger/route-search', methods=['GET', 'POST'])
@login_required
def route_search():
    flights = get_all_flights()
    cities = set()
    for flight in flights.values():
        cities.add(flight['origin'])
        cities.add(flight['destination'])
    cities = sorted(list(cities))
    
    if request.method == 'POST':
        origin = request.form.get('origin')
        destination = request.form.get('destination')
        
        # Find best multi-leg route
        graph = build_flight_graph()
        path, total_miles = graph.dijkstra(origin, destination)
        
        # Calculate total price
        total_price = 0
        if path:
            total_price = sum(flight['price'] for flight in path)
        
        # Find direct flights for comparison
        direct_flights = search_flights(origin, destination)
        
        # Get coordinates for the path
        path_coords = []
        if path:
            # Add origin
            origin_coords = get_city_coordinates(path[0]['origin'])
            if origin_coords:
                path_coords.append({'name': path[0]['origin'], 'lat': origin_coords[0], 'lon': origin_coords[1]})
            
            # Add destinations of each leg
            for flight in path:
                dest_coords = get_city_coordinates(flight['destination'])
                if dest_coords:
                    path_coords.append({'name': flight['destination'], 'lat': dest_coords[0], 'lon': dest_coords[1]})
        
        return render_template('passenger/route_search.html', 
                             cities=cities, 
                             path=path, 
                             total_miles=total_miles,
                             total_price=total_price,
                             direct_flights=direct_flights,
                             selected_origin=origin,
                             selected_destination=destination,
                             searched=True,
                             path_coords=path_coords)
                             
    return render_template('passenger/route_search.html', cities=cities)

@passenger_bp.route('/passenger/book_route', methods=['POST'])
@login_required
def book_route():
    flight_ids = request.form.get('flight_ids', '').split(',')
    user_email = session.get('user')
    
    if not user_email:
        flash('You must be logged in to book flights.', 'danger')
        return redirect(url_for('main.login'))

    # Verify availability for ALL flights first
    for flight_id in flight_ids:
        flight_id = flight_id.strip()
        if not flight_id: continue
        
        if not there_is_available_seats(flight_id) or not find_flight_by_code(flight_id):
            flash(f'Flight {flight_id} is no longer available. Booking cancelled.', 'danger')
            return redirect(url_for('passenger.route_search'))

    # Book all flights
    booked_codes = []
    for flight_id in flight_ids:
        flight_id = flight_id.strip()
        if not flight_id: continue
        
        flight = find_flight_by_code(flight_id)
        update_available_seats(flight_id)
        
        reservation_code = str(uuid.uuid4())[:8].upper()
        add_booked_flight(user_email, flight_id, flight['airline_miles'], reservation_code)
        booked_codes.append(reservation_code)
        
    flash(f'Route booked successfully! Reservation Codes: {", ".join(booked_codes)}', 'success')
    return redirect(url_for('passenger.profile'))

@passenger_bp.route('/passenger/profile')
@login_required
def profile():
    user_email = session.get('user')
    user = find_user_by_email(user_email)
    
    total_miles = 0
    if user and 'booked_flights' in user:
        total_miles = sum(flight.get('miles', 0) for flight in user['booked_flights'])
        
    return render_template('passenger/profile.html', user=user, total_miles=total_miles)

@passenger_bp.route('/passenger/book_flight/<flight_id>')
@login_required
def book_flight(flight_id):
    flight = find_flight_by_code(flight_id)
    if not there_is_available_seats(flight_id) or not flight:
        flash('Flight not found or no available seats!', 'danger')
    else:
        update_available_seats(flight_id)
        
        # Add flight to user's booked_flights
        user_email = session.get('user')
        if user_email:
            reservation_code = str(uuid.uuid4())[:8].upper()
            add_booked_flight(user_email, flight_id, flight['airline_miles'], reservation_code)
            
        flash(f'Flight booked successfully! Reservation Code: {reservation_code}', 'success')

    flights = get_all_flights()
    return render_template('passenger/pHome.html', flights=flights)