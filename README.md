# Movie Magic - Cloud-Based Movie Ticket Booking System

A complete, production-ready movie ticket booking system built with Flask, AWS DynamoDB, AWS SNS, and deployed on AWS EC2.

## 🎬 Features

- **User Authentication**: Secure registration and login with password hashing
- **Movie Management**: Browse movies by city and genre
- **Interactive Seat Selection**: Visual seat map with real-time availability
- **Atomic Booking**: Prevents double-booking with DynamoDB conditional updates
- **Email Notifications**: AWS SNS integration for booking confirmations
- **Booking History**: View all your past bookings
- **Responsive UI**: Modern Bootstrap-based interface

## 🏗️ Architecture

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Flask App  │ ◄─── EC2 Instance
│   (app.py)  │
└──────┬──────┘
       │
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  DynamoDB   │ │     SNS     │ │   Session   │
│   Tables    │ │   (Email)   │ │   Storage   │
└─────────────┘ └─────────────┘ └─────────────┘
```

## 📋 Prerequisites

- Python 3.8 or higher
- AWS Account with appropriate permissions
- AWS CLI configured (optional, for easier setup)
- Git (for cloning)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd movie_magic
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. AWS Setup

#### A. Configure AWS Credentials

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your AWS credentials:

```env
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
SECRET_KEY=your-secret-key-change-in-production
FLASK_ENV=development
SNS_TOPIC_ARN=  # Will be set after SNS setup
```

#### B. Set Up DynamoDB Tables

Run the DynamoDB setup script:

```bash
python aws/dynamodb_setup.py
```

This will create:
- `movie_magic_users` - User accounts
- `movie_magic_movies` - Movie listings
- `movie_magic_bookings` - Booking records

The script will also offer to seed sample movies.

#### C. Set Up SNS for Email Notifications

Run the SNS setup script:

```bash
python aws/sns_setup.py
```

Follow the prompts to:
1. Create an SNS topic
2. Subscribe email addresses
3. Copy the Topic ARN to your `.env` file

**Important**: Subscribers must confirm their email subscription by clicking the confirmation link sent to their email.

### 5. Run the Application Locally

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## ☁️ AWS EC2 Deployment

### Step 1: Launch EC2 Instance

1. Go to AWS EC2 Console
2. Click "Launch Instance"
3. Choose:
   - **AMI**: Amazon Linux 2023 or Ubuntu 22.04 LTS
   - **Instance Type**: t2.micro (free tier) or t3.small (recommended)
   - **Key Pair**: Create or select an existing key pair
   - **Security Group**: Create with rules:
     - SSH (22) - Your IP
     - HTTP (80) - 0.0.0.0/0
     - Custom TCP (5000) - 0.0.0.0/0 (for Flask)
4. Launch instance

### Step 2: Connect to EC2 Instance

```bash
ssh -i your-key.pem ec2-user@your-ec2-ip
```

### Step 3: Install Dependencies on EC2

```bash
# Update system
sudo yum update -y  # Amazon Linux
# OR
sudo apt update && sudo apt upgrade -y  # Ubuntu

# Install Python 3 and pip
sudo yum install python3 python3-pip git -y  # Amazon Linux
# OR
sudo apt install python3 python3-pip python3-venv git -y  # Ubuntu

# Install AWS CLI (if not already installed)
pip3 install awscli boto3
```

### Step 4: Clone and Setup Application

```bash
# Clone your repository
git clone <your-repo-url>
cd movie_magic

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create `.env` file on EC2:

```bash
nano .env
```

Add your AWS credentials and configuration:

```env
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
SECRET_KEY=generate-a-strong-secret-key-here
FLASK_ENV=production
SNS_TOPIC_ARN=arn:aws:sns:us-east-1:123456789012:movie-magic-bookings
```

**Security Best Practice**: Use IAM roles instead of access keys when possible.

### Step 6: Set Up IAM Role (Recommended)

Instead of using access keys, attach an IAM role to your EC2 instance:

1. Create IAM Role with policies:
   - `AmazonDynamoDBFullAccess` (or custom policy with specific table access)
   - `AmazonSNSFullAccess` (or custom policy with specific topic access)

2. Attach role to EC2 instance:
   - EC2 Console → Instances → Select instance → Actions → Security → Modify IAM role

3. Remove AWS credentials from `.env` (boto3 will use IAM role automatically)

### Step 7: Run Application with Gunicorn

Install Gunicorn:

```bash
pip install gunicorn
```

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/movie-magic.service
```

Add the following:

```ini
[Unit]
Description=Movie Magic Flask Application
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/movie_magic
Environment="PATH=/home/ec2-user/movie_magic/venv/bin"
ExecStart=/home/ec2-user/movie_magic/venv/bin/gunicorn --bind 0.0.0.0:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl start movie-magic
sudo systemctl enable movie-magic
sudo systemctl status movie-magic
```

### Step 8: Set Up Nginx Reverse Proxy (Optional but Recommended)

Install Nginx:

```bash
sudo yum install nginx -y  # Amazon Linux
# OR
sudo apt install nginx -y  # Ubuntu
```

Configure Nginx:

```bash
sudo nano /etc/nginx/conf.d/movie-magic.conf
```

Add:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Start Nginx:

```bash
sudo systemctl start nginx
sudo systemctl enable nginx
sudo nginx -t  # Test configuration
```

## 🔐 IAM Permissions Required

Your AWS user/role needs the following permissions:

### DynamoDB Permissions

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "dynamodb:PutItem",
                "dynamodb:GetItem",
                "dynamodb:UpdateItem",
                "dynamodb:DeleteItem",
                "dynamodb:Scan",
                "dynamodb:Query"
            ],
            "Resource": [
                "arn:aws:dynamodb:*:*:table/movie_magic_*",
                "arn:aws:dynamodb:*:*:table/movie_magic_*/index/*"
            ]
        }
    ]
}
```

### SNS Permissions

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "sns:Publish",
                "sns:Subscribe",
                "sns:CreateTopic",
                "sns:ListTopics"
            ],
            "Resource": "*"
        }
    ]
}
```

## 📁 Project Structure

```
movie_magic/
│
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
├── README.md             # This file
│
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── movies.html
│   ├── seats.html
│   ├── booking_success.html
│   └── my_bookings.html
│
├── static/               # Static files
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
└── aws/                  # AWS setup scripts
    ├── dynamodb_setup.py
    └── sns_setup.py
```

## 🗄️ Database Schema

### Users Table (`movie_magic_users`)
- **Partition Key**: `email` (String)
- Attributes: `name`, `password` (hashed), `created_at`

### Movies Table (`movie_magic_movies`)
- **Partition Key**: `movie_id` (String)
- Attributes: `title`, `genre`, `city`, `language`, `rating`, `showtimes` (List), `total_seats`, `available_seats` (List)

### Bookings Table (`movie_magic_bookings`)
- **Partition Key**: `booking_id` (String)
- **GSI**: `user-email-index` on `user_email`
- Attributes: `user_email`, `movie_id`, `movie_name`, `date`, `time`, `seat_numbers` (List), `total_amount`, `booking_date`

## 🧪 Testing the Application

1. **Register a new user**
   - Go to `/register`
   - Fill in name, email, password
   - Submit

2. **Login**
   - Go to `/login`
   - Enter credentials
   - You'll be redirected to dashboard

3. **Browse Movies**
   - Select a city or genre from dashboard
   - Or click "View All Movies"

4. **Book Seats**
   - Click "Book Seats" on any movie
   - Select date and showtime
   - Click on available seats (green)
   - Click "Book Now"
   - Check your email for confirmation

5. **View Bookings**
   - Click "My Bookings" in navigation
   - See all your past bookings

## 🐛 Troubleshooting

### DynamoDB Connection Issues
- Verify AWS credentials in `.env`
- Check IAM permissions
- Ensure region matches your tables

### SNS Email Not Sending
- Verify SNS Topic ARN in `.env`
- Check email subscription confirmation
- Verify IAM permissions for SNS

### Seat Booking Fails
- Check DynamoDB table exists
- Verify `available_seats` field format (should be list)
- Check CloudWatch logs for errors

### EC2 Deployment Issues
- Check security group allows port 5000
- Verify Gunicorn service is running: `sudo systemctl status movie-magic`
- Check logs: `sudo journalctl -u movie-magic -f`

## 🔒 Security Best Practices

1. **Never commit `.env` file** - It's in `.gitignore`
2. **Use IAM roles** instead of access keys when possible
3. **Change SECRET_KEY** in production
4. **Enable HTTPS** using AWS Certificate Manager and Application Load Balancer
5. **Use strong passwords** for user accounts
6. **Regularly update dependencies**: `pip list --outdated`

## 📊 Monitoring

### CloudWatch Logs
- Application logs are printed to stdout/stderr
- Configure CloudWatch Logs agent to collect logs

### DynamoDB Metrics
- Monitor read/write capacity
- Set up CloudWatch alarms for throttling

## 🚀 Scaling Considerations

- **DynamoDB**: Use on-demand billing for unpredictable traffic
- **EC2**: Use Auto Scaling Groups for high availability
- **Load Balancer**: Add Application Load Balancer for multiple instances
- **Caching**: Consider ElastiCache for frequently accessed data
- **CDN**: Use CloudFront for static assets

## 📝 License

This project is provided as-is for educational and demonstration purposes.

## 👥 Support

For issues or questions:
1. Check the troubleshooting section
2. Review AWS CloudWatch logs
3. Verify IAM permissions
4. Check DynamoDB table structure

## 🎯 Future Enhancements

- Payment integration (Stripe/PayPal)
- Movie reviews and ratings
- Admin panel for movie management
- Mobile app (React Native)
- Real-time seat availability updates (WebSockets)
- Multi-language support
- Advanced search and filtering

---

**Built with ❤️ using Flask, AWS DynamoDB, AWS SNS, and Bootstrap**
