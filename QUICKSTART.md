# Quick Start Guide - Movie Magic

## 🚀 Run Without AWS (Local Mode)

You can run the app **without any AWS credentials**. It will use SQLite and seed sample movies automatically.

### Step 1: Install Dependencies
```bash
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2: (Optional) Create .env
```bash
copy .env.example .env   # Windows
# or: cp .env.example .env   # Linux/Mac
```
Leave `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` **empty** in `.env` to use **local mode**. You can leave the whole `.env` as-is from `.env.example`.

### Step 3: Run the Application
```bash
python app.py
```
You should see: `Running in LOCAL MODE (SQLite). No AWS credentials required.`

Visit: **http://localhost:5000**

Register, login, browse movies, and book seats. No AWS setup needed.

---

## ☁️ Full Setup With AWS (Optional)

Use this when you want DynamoDB and email (SNS).

### Step 1–2: Same as above

### Step 3: Configure AWS in .env
Set in `.env`:
- `AWS_ACCESS_KEY_ID=your_key`
- `AWS_SECRET_ACCESS_KEY=your_secret`

### Step 4: Set Up DynamoDB Tables
```bash
python aws/dynamodb_setup.py
# Choose 'y' when asked to seed sample movies
```

### Step 5: Set Up SNS (Optional - for email notifications)
```bash
python aws/sns_setup.py
# Copy the Topic ARN to your .env as SNS_TOPIC_ARN=...
```

### Step 6: Run the Application
```bash
python app.py
```

Visit: `http://localhost:5000`

## ✅ Verify Setup

1. **Register** a new account at `/register`
2. **Login** with your credentials
3. **Browse movies** from the dashboard
4. **Book seats** for any movie
5. **Check email** for booking confirmation (if SNS is configured)

## 🐛 Common Issues

### "Table does not exist"
- Run `python aws/dynamodb_setup.py` to create tables

### "No module named 'boto3'"
- Activate virtual environment: `source venv/bin/activate`
- Install dependencies: `pip install -r requirements.txt`

### "Invalid credentials"
- Check `.env` file exists and has correct AWS credentials
- Verify AWS credentials have DynamoDB and SNS permissions

### "Email not sending"
- Run `python aws/sns_setup.py` to set up SNS
- Check email subscription confirmation
- Verify `SNS_TOPIC_ARN` in `.env`

## 📚 Next Steps

- Read `README.md` for detailed documentation
- Deploy to EC2 using `deploy_ec2.sh` script
- Configure IAM roles for production
- Set up HTTPS with AWS Certificate Manager

---

**Need help?** Check the full `README.md` for comprehensive documentation.
