"""
AWS SNS Setup Script for Movie Magic
Run this script to create SNS topic and subscribe email addresses
"""
import boto3
from botocore.exceptions import ClientError
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')

sns_client = boto3.client(
    'sns',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

TOPIC_NAME = 'movie-magic-bookings'


def create_sns_topic():
    """Create SNS topic for booking notifications"""
    try:
        response = sns_client.create_topic(Name=TOPIC_NAME)
        topic_arn = response['TopicArn']
        print(f"✓ SNS Topic created: {topic_arn}")
        return topic_arn
    except ClientError as e:
        if e.response['Error']['Code'] == 'InvalidParameter':
            # Topic might already exist, try to get it
            try:
                topics = sns_client.list_topics()
                for topic in topics['Topics']:
                    if TOPIC_NAME in topic['TopicArn']:
                        print(f"✓ SNS Topic already exists: {topic['TopicArn']}")
                        return topic['TopicArn']
            except:
                pass
        print(f"Error creating SNS topic: {e}")
        raise


def subscribe_email(topic_arn, email):
    """Subscribe an email address to the SNS topic"""
    try:
        response = sns_client.subscribe(
            TopicArn=topic_arn,
            Protocol='email',
            Endpoint=email
        )
        subscription_arn = response['SubscriptionArn']
        print(f"✓ Subscription created for {email}")
        print(f"  Please check your email and confirm the subscription!")
        return subscription_arn
    except ClientError as e:
        print(f"Error subscribing {email}: {e}")
        return None


if __name__ == '__main__':
    print("=" * 50)
    print("Movie Magic - SNS Setup")
    print("=" * 50)
    
    try:
        topic_arn = create_sns_topic()
        
        print(f"\nTopic ARN: {topic_arn}")
        print("\n" + "=" * 50)
        print("IMPORTANT: Add this Topic ARN to your .env file:")
        print(f"SNS_TOPIC_ARN={topic_arn}")
        print("=" * 50)
        
        # Subscribe email addresses
        print("\nSubscribe email addresses to receive booking notifications:")
        while True:
            email = input("\nEnter email address (or 'done' to finish): ")
            if email.lower() == 'done':
                break
            if '@' in email:
                subscribe_email(topic_arn, email)
            else:
                print("Invalid email address")
        
        print("\n" + "=" * 50)
        print("SNS Setup Complete!")
        print("=" * 50)
        print("\nNote: Email subscribers must confirm their subscription")
        print("by clicking the confirmation link sent to their email.")
        
    except Exception as e:
        print(f"\nError during setup: {e}")
        print("Please check your AWS credentials and permissions.")
