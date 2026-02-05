"""
Quick start script for Movie Magic
Checks environment setup before running the app
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

def check_environment():
    """Check if required environment variables are set"""
    required_vars = ['AWS_REGION']
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    # AWS credentials can be from env vars or IAM role
    has_aws_creds = (
        os.environ.get('AWS_ACCESS_KEY_ID') and os.environ.get('AWS_SECRET_ACCESS_KEY')
    ) or os.path.exists('/.aws/credentials')  # Check for AWS credentials file
    
    if missing_vars:
        print("⚠️  Warning: Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these in your .env file or environment")
    
    if not has_aws_creds:
        print("⚠️  Warning: AWS credentials not found in environment variables.")
        print("   The app will attempt to use IAM role credentials if running on EC2.")
        print("   For local development, please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in .env")
    
    print("\n" + "="*50)
    print("Starting Movie Magic Application...")
    print("="*50 + "\n")

if __name__ == '__main__':
    check_environment()
    
    # Import and run the app
    from app import app
    app.run(host='0.0.0.0', port=5000, debug=os.environ.get('FLASK_ENV') == 'development')
