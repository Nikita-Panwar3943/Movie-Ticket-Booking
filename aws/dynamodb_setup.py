"""
DynamoDB Table Setup Script for Movie Magic
Run this script to create all required DynamoDB tables
"""
import boto3
from botocore.exceptions import ClientError
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')

dynamodb = boto3.resource(
    'dynamodb',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)


def create_users_table():
    """Create users table"""
    try:
        table = dynamodb.create_table(
            TableName='movie_magic_users',
            KeySchema=[
                {
                    'AttributeName': 'email',
                    'KeyType': 'HASH'  # Partition key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'email',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        print("Creating users table...")
        table.wait_until_exists()
        print("✓ Users table created successfully!")
        return table
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("✓ Users table already exists")
            return dynamodb.Table('movie_magic_users')
        else:
            print(f"Error creating users table: {e}")
            raise


def create_movies_table():
    """Create movies table"""
    try:
        table = dynamodb.create_table(
            TableName='movie_magic_movies',
            KeySchema=[
                {
                    'AttributeName': 'movie_id',
                    'KeyType': 'HASH'  # Partition key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'movie_id',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        print("Creating movies table...")
        table.wait_until_exists()
        print("✓ Movies table created successfully!")
        return table
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("✓ Movies table already exists")
            return dynamodb.Table('movie_magic_movies')
        else:
            print(f"Error creating movies table: {e}")
            raise


def create_bookings_table():
    """Create bookings table"""
    try:
        table = dynamodb.create_table(
            TableName='movie_magic_bookings',
            KeySchema=[
                {
                    'AttributeName': 'booking_id',
                    'KeyType': 'HASH'  # Partition key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'booking_id',
                    'AttributeType': 'S'
                },
                {
                    'AttributeName': 'user_email',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST',
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'user-email-index',
                    'KeySchema': [
                        {
                            'AttributeName': 'user_email',
                            'KeyType': 'HASH'
                        }
                    ],
                    'Projection': {
                        'ProjectionType': 'ALL'
                    }
                }
            ]
        )
        print("Creating bookings table...")
        table.wait_until_exists()
        print("✓ Bookings table created successfully!")
        return table
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("✓ Bookings table already exists")
            return dynamodb.Table('movie_magic_bookings')
        else:
            print(f"Error creating bookings table: {e}")
            raise


def seed_sample_movies():
    """Seed sample movies data"""
    movies_table = dynamodb.Table('movie_magic_movies')
    
    sample_movies = [
        {
            'movie_id': 'MOV001',
            'title': 'The Dark Knight',
            'genre': 'Action',
            'city': 'New York',
            'language': 'English',
            'rating': 'PG-13',
            'showtimes': ['10:00 AM', '2:00 PM', '6:00 PM', '9:30 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        },
        {
            'movie_id': 'MOV002',
            'title': 'Inception',
            'genre': 'Sci-Fi',
            'city': 'New York',
            'language': 'English',
            'rating': 'PG-13',
            'showtimes': ['11:00 AM', '3:00 PM', '7:00 PM', '10:30 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        },
        {
            'movie_id': 'MOV003',
            'title': 'The Matrix',
            'genre': 'Sci-Fi',
            'city': 'Los Angeles',
            'language': 'English',
            'rating': 'R',
            'showtimes': ['12:00 PM', '4:00 PM', '8:00 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        },
        {
            'movie_id': 'MOV004',
            'title': 'Interstellar',
            'genre': 'Sci-Fi',
            'city': 'Los Angeles',
            'language': 'English',
            'rating': 'PG-13',
            'showtimes': ['1:00 PM', '5:00 PM', '9:00 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        },
        {
            'movie_id': 'MOV005',
            'title': 'Pulp Fiction',
            'genre': 'Crime',
            'city': 'Chicago',
            'language': 'English',
            'rating': 'R',
            'showtimes': ['2:00 PM', '6:00 PM', '10:00 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        },
        {
            'movie_id': 'MOV006',
            'title': 'The Godfather',
            'genre': 'Crime',
            'city': 'Chicago',
            'language': 'English',
            'rating': 'R',
            'showtimes': ['3:00 PM', '7:00 PM', '11:00 PM'],
            'total_seats': 100,
            'available_seats': [f'R{i}C{j}' for i in range(1, 11) for j in range(1, 11)]
        }
    ]
    
    print("\nSeeding sample movies...")
    for movie in sample_movies:
        try:
            movies_table.put_item(Item=movie)
            print(f"✓ Added: {movie['title']}")
        except ClientError as e:
            print(f"Error adding {movie['title']}: {e}")
    
    print("\nSample movies seeded successfully!")


if __name__ == '__main__':
    print("=" * 50)
    print("Movie Magic - DynamoDB Setup")
    print("=" * 50)
    
    try:
        create_users_table()
        create_movies_table()
        create_bookings_table()
        
        print("\n" + "=" * 50)
        print("All tables created successfully!")
        print("=" * 50)
        
        # Ask if user wants to seed sample data
        seed = input("\nDo you want to seed sample movies? (y/n): ")
        if seed.lower() == 'y':
            seed_sample_movies()
        
    except Exception as e:
        print(f"\nError during setup: {e}")
        print("Please check your AWS credentials and permissions.")
