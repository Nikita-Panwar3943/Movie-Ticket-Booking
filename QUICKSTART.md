# Quick Start Guide - Movie Magic (AWS Deployment)

This project is now **AWS-first**: it always uses **DynamoDB** for data and **SNS** for email (if configured).  
You can run it **locally against AWS** or **on EC2** (recommended) using IAM roles.

---

## 1. Install dependencies (local or EC2)

```bash
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

---

## 2. Configure AWS

Create `.env` from the example:

```bash
copy .env.example .env   # Windows
# or
cp .env.example .env     # Linux/Mac
```

Then edit `.env`:

```env
AWS_REGION=us-east-1

# Option A: Local development with access keys
AWS_ACCESS_KEY_ID=YOUR_ACCESS_KEY
AWS_SECRET_ACCESS_KEY=YOUR_SECRET_KEY

# Option B: EC2 with IAM role (recommended)
# Leave AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY EMPTY

SECRET_KEY=your-secret-key-change-in-production
FLASK_ENV=production

# After SNS setup:
SNS_TOPIC_ARN=arn:aws:sns:us-east-1:123456789012:movie-magic-bookings
```

On **EC2**, prefer **IAM roles**:
- Attach a role with permissions for DynamoDB and SNS.
- Leave `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` blank.

---

## 3. Create DynamoDB tables

```bash
python aws/dynamodb_setup.py
# Choose 'y' when asked to seed sample movies
```

This creates:
- `movie_magic_users`
- `movie_magic_movies`
- `movie_magic_bookings` (+ `user-email-index` GSI)

---

## 4. Configure SNS for email (optional but recommended)

```bash
python aws/sns_setup.py
```

Follow the prompts to:
1. Create the SNS topic.
2. Subscribe your email(s).
3. Copy the printed **Topic ARN** into `.env` as `SNS_TOPIC_ARN=...`.
4. Confirm the subscription from your email inbox.

If `SNS_TOPIC_ARN` is not set, bookings still work, but emails are skipped.

---

## 5. Run the application

### Local (talking to AWS)

```bash
python app.py
```

Then open: `http://localhost:5000`

### On EC2

Use the provided script:

```bash
chmod +x deploy_ec2.sh
./deploy_ec2.sh
```

This script:
- Creates a virtualenv.
- Installs dependencies.
- Sets up a `movie-magic` systemd service using Gunicorn.

Access the app via:
- `http://EC2_PUBLIC_IP:5000` (or behind Nginx/ALB if configured).

---

## 6. Verify end-to-end

1. Register a new user (`/register`).
2. Login.
3. Browse movies from the dashboard.
4. Select seats and go through the **payment demo** step.
5. Confirm the booking success page.
6. Check your email (if SNS configured) for confirmation.

---

## 7. Troubleshooting

- **DynamoDB table errors**  
  - Ensure `aws/dynamodb_setup.py` was run successfully.  
  - Check AWS Region in `.env` matches where tables were created.

- **`NoCredentialsError` or auth issues**  
  - For local: verify `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` in `.env`.  
  - For EC2: ensure the instance has an IAM role with DynamoDB + SNS permissions.

- **Emails not sending**  
  - Ensure `SNS_TOPIC_ARN` is set in `.env`.  
  - Check that your email subscription is confirmed.

---

For deeper AWS deployment guidance (Nginx, HTTPS, scaling), see `README.md`.
