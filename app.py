"""
Movie Magic - Cloud-based Movie Ticket Booking System
Flask Backend Application
"""
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import uuid
import json
from datetime import datetime
import os
from dotenv import load_dotenv
from config import Config
from botocore.exceptions import ClientError
from storage import ConditionalCheckFailedException

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

# Use local SQLite storage when AWS credentials are not set
if app.config.get('USE_LOCAL_MODE'):
    from storage import (
        init_db,
        LocalUsersTable,
        LocalMoviesTable,
        LocalBookingsTable,
    )
    init_db()
    users_table = LocalUsersTable()
    movies_table = LocalMoviesTable()
    bookings_table = LocalBookingsTable()
    sns_client = None
    print("Running in LOCAL MODE (SQLite). No AWS credentials required.")
else:
    import boto3
    dynamodb = boto3.resource(
        'dynamodb',
        region_name=app.config['AWS_REGION'],
        aws_access_key_id=app.config['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=app.config['AWS_SECRET_ACCESS_KEY']
    )
    sns_client = boto3.client(
        'sns',
        region_name=app.config['AWS_REGION'],
        aws_access_key_id=app.config['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=app.config['AWS_SECRET_ACCESS_KEY']
    )
    users_table = dynamodb.Table(app.config['USERS_TABLE'])
    movies_table = dynamodb.Table(app.config['MOVIES_TABLE'])
    bookings_table = dynamodb.Table(app.config['BOOKINGS_TABLE'])


# Helper Functions
def is_logged_in():
    """Check if user is logged in"""
    return 'user_email' in session


def require_login(f):
    """Decorator to require login"""
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function


def send_booking_email(user_email, booking_details):
    """Send booking confirmation email via SNS (skipped in local mode)."""
    try:
        if sns_client is None or not app.config['SNS_TOPIC_ARN']:
            print(f"[Local mode] Booking confirmation (email not sent): {booking_details['booking_id']}")
            return False
        
        subject = f"Booking Confirmation - {booking_details['movie_name']}"
        message = f"""
        Thank you for booking with Movie Magic!
        
        Booking Details:
        - Booking ID: {booking_details['booking_id']}
        - Movie: {booking_details['movie_name']}
        - Date: {booking_details['date']}
        - Time: {booking_details['time']}
        - Seats: {', '.join(booking_details['seat_numbers'])}
        - Total Seats: {len(booking_details['seat_numbers'])}
        
        Enjoy your movie!
        """
        
        response = sns_client.publish(
            TopicArn=app.config['SNS_TOPIC_ARN'],
            Message=message,
            Subject=subject,
            MessageAttributes={
                'email': {
                    'DataType': 'String',
                    'StringValue': user_email
                }
            }
        )
        print(f"Email sent successfully. MessageId: {response['MessageId']}")
        return True
    except ClientError as e:
        print(f"Error sending email: {e}")
        return False


# Routes
@app.route('/')
def index():
    """Home page - redirect to dashboard if logged in, else login"""
    if is_logged_in():
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not name or not email or not password:
            flash('All fields are required', 'danger')
            return render_template('register.html')
        
        # Check if user already exists
        try:
            response = users_table.get_item(Key={'email': email})
            if 'Item' in response:
                flash('Email already registered. Please login.', 'warning')
                return redirect(url_for('login'))
        except ClientError as e:
            flash('Error checking user existence', 'danger')
            return render_template('register.html')
        
        # Create new user
        try:
            hashed_password = generate_password_hash(password)
            users_table.put_item(
                Item={
                    'email': email,
                    'name': name,
                    'password': hashed_password,
                    'created_at': datetime.now().isoformat()
                }
            )
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except ClientError as e:
            flash('Registration failed. Please try again.', 'danger')
            return render_template('register.html')
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Email and password are required', 'danger')
            return render_template('login.html')
        
        try:
            response = users_table.get_item(Key={'email': email})
            if 'Item' not in response:
                flash('Invalid email or password', 'danger')
                return render_template('login.html')
            
            user = response['Item']
            if check_password_hash(user['password'], password):
                session['user_email'] = email
                session['user_name'] = user['name']
                session.permanent = True
                flash(f'Welcome back, {user["name"]}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password', 'danger')
                return render_template('login.html')
        except ClientError as e:
            flash('Login failed. Please try again.', 'danger')
            return render_template('login.html')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@require_login
def dashboard():
    """User dashboard - show available cities and genres"""
    try:
        # Get unique cities and genres from movies
        response = movies_table.scan(
            ProjectionExpression='city, #g',
            ExpressionAttributeNames={'#g': 'genre'}
        )
        
        cities = set()
        genres = set()
        
        for item in response.get('Items', []):
            if 'city' in item:
                cities.add(item['city'])
            if 'genre' in item:
                genres.add(item['genre'])
        
        return render_template('dashboard.html', 
                             cities=sorted(cities), 
                             genres=sorted(genres),
                             user_name=session.get('user_name'))
    except ClientError as e:
        flash('Error loading dashboard', 'danger')
        return render_template('dashboard.html', cities=[], genres=[], user_name=session.get('user_name'))


@app.route('/movies')
@require_login
def movies():
    """Display movies filtered by city and genre"""
    city = request.args.get('city', '')
    genre = request.args.get('genre', '')
    
    try:
        if city and genre:
            # Filter by both city and genre
            response = movies_table.scan(
                FilterExpression='city = :city AND #g = :genre',
                ExpressionAttributeValues={
                    ':city': city,
                    ':genre': genre
                },
                ExpressionAttributeNames={'#g': 'genre'}
            )
        elif city:
            response = movies_table.scan(
                FilterExpression='city = :city',
                ExpressionAttributeValues={':city': city}
            )
        elif genre:
            response = movies_table.scan(
                FilterExpression='#g = :genre',
                ExpressionAttributeValues={':genre': genre},
                ExpressionAttributeNames={'#g': 'genre'}
            )
        else:
            response = movies_table.scan()
        
        movies_list = response.get('Items', [])
        return render_template('movies.html', movies=movies_list, city=city, genre=genre)
    except ClientError as e:
        flash('Error loading movies', 'danger')
        return render_template('movies.html', movies=[], city=city, genre=genre)


@app.route('/seats/<movie_id>')
@require_login
def seats(movie_id):
    """Display seat selection page for a movie"""
    try:
        response = movies_table.get_item(Key={'movie_id': movie_id})
        if 'Item' not in response:
            flash('Movie not found', 'danger')
            return redirect(url_for('movies'))
        
        movie = response['Item']
        return render_template('seats.html', movie=movie)
    except ClientError as e:
        flash('Error loading movie details', 'danger')
        return redirect(url_for('movies'))


@app.route('/api/book-seats', methods=['POST'])
@require_login
def book_seats():
    """API endpoint to book seats atomically"""
    data = request.get_json()
    movie_id = data.get('movie_id')
    seat_numbers = data.get('seat_numbers', [])
    date = data.get('date')
    time = data.get('time')
    
    if not movie_id or not seat_numbers or not date or not time:
        return jsonify({'success': False, 'message': 'Missing required fields'}), 400
    
    try:
        # Get movie details
        movie_response = movies_table.get_item(Key={'movie_id': movie_id})
        if 'Item' not in movie_response:
            return jsonify({'success': False, 'message': 'Movie not found'}), 404
        
        movie = movie_response['Item']
        
        # Check if seats are available (atomic check)
        available_seats = set(movie.get('available_seats', []))
        requested_seats = set(seat_numbers)
        
        if not requested_seats.issubset(available_seats):
            return jsonify({
                'success': False, 
                'message': 'Some selected seats are no longer available'
            }), 400
        
        # Update movie with new available seats (atomic update)
        new_available_seats = list(available_seats - requested_seats)
        
        movies_table.update_item(
            Key={'movie_id': movie_id},
            UpdateExpression='SET available_seats = :seats',
            ConditionExpression='available_seats = :old_seats',
            ExpressionAttributeValues={
                ':seats': new_available_seats,
                ':old_seats': list(available_seats)
            }
        )
        
        # Create booking record
        booking_id = str(uuid.uuid4())
        booking_details = {
            'booking_id': booking_id,
            'user_email': session['user_email'],
            'movie_id': movie_id,
            'movie_name': movie['title'],
            'date': date,
            'time': time,
            'seat_numbers': seat_numbers,
            'total_amount': len(seat_numbers) * 10,  # $10 per seat
            'booking_date': datetime.now().isoformat()
        }
        
        bookings_table.put_item(Item=booking_details)
        
        # Send confirmation email
        send_booking_email(session['user_email'], booking_details)
        
        return jsonify({
            'success': True,
            'booking_id': booking_id,
            'message': 'Seats booked successfully!'
        })
        
    except ConditionalCheckFailedException:
        return jsonify({
            'success': False,
            'message': 'Seats were booked by another user. Please try again.'
        }), 409
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return jsonify({
                'success': False,
                'message': 'Seats were booked by another user. Please try again.'
            }), 409
        return jsonify({'success': False, 'message': f'Booking failed: {str(e)}'}), 500


@app.route('/booking-success/<booking_id>')
@require_login
def booking_success(booking_id):
    """Display booking confirmation page"""
    try:
        response = bookings_table.get_item(Key={'booking_id': booking_id})
        if 'Item' not in response:
            flash('Booking not found', 'danger')
            return redirect(url_for('dashboard'))
        
        booking = response['Item']
        # Verify booking belongs to logged-in user
        if booking['user_email'] != session['user_email']:
            flash('Unauthorized access', 'danger')
            return redirect(url_for('dashboard'))
        
        return render_template('booking_success.html', booking=booking)
    except ClientError as e:
        flash('Error loading booking details', 'danger')
        return redirect(url_for('dashboard'))


@app.route('/my-bookings')
@require_login
def my_bookings():
    """Display user's booking history"""
    try:
        # Use GSI to query bookings by user_email (more efficient than scan)
        response = bookings_table.query(
            IndexName='user-email-index',
            KeyConditionExpression='user_email = :email',
            ExpressionAttributeValues={':email': session['user_email']}
        )
        bookings = response.get('Items', [])
        # Sort by booking date (newest first)
        bookings.sort(key=lambda x: x.get('booking_date', ''), reverse=True)
        return render_template('my_bookings.html', bookings=bookings)
    except ClientError as e:
        # Fallback to scan if GSI doesn't exist yet
        try:
            response = bookings_table.scan(
                FilterExpression='user_email = :email',
                ExpressionAttributeValues={':email': session['user_email']}
            )
            bookings = response.get('Items', [])
            bookings.sort(key=lambda x: x.get('booking_date', ''), reverse=True)
            return render_template('my_bookings.html', bookings=bookings)
        except:
            flash('Error loading bookings', 'danger')
            return render_template('my_bookings.html', bookings=[])


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])
