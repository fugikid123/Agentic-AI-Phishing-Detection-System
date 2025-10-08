# Agentic AI Phishing Detection System

A sophisticated AI-powered email phishing detection system that demonstrates autonomous operation, goal-oriented behavior, adaptive decision-making, and learning capabilities in cybersecurity.

## 🎯 What This Project Does

This system automatically analyzes emails to detect phishing attempts using advanced AI techniques. It can:
- **Analyze emails** in real-time to detect phishing attempts
- **Learn from feedback** to improve its detection accuracy
- **Adapt its behavior** based on new threats and patterns
- **Provide explanations** for its decisions
- **Integrate with Gmail** for automated email processing

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8 or higher
- A modern web browser
- (Optional) Gmail account for email integration

### Step 1: Download and Setup
1. Download this project to your computer
2. Open a command prompt or terminal
3. Navigate to the project folder:
   ```bash
   cd phish-demo
   ```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

### Step 3: Install Required Software
```bash
# Install from requirements file (recommended)
pip install -r requirements.txt

# Or install individually
pip install fastapi uvicorn requests python-multipart
```

### Step 4: Run the System
```bash
python -m uvicorn main:app --reload
```

### Step 5: Open the Web Interface
1. Open your web browser
2. Go to: `http://127.0.0.1:8000`
3. You should see the phishing detection interface

## 📖 How to Use

### Testing Email Detection
1. **Enter email details** in the web interface:
   - Sender email address
   - Email subject
   - Email content
2. **Click "Analyze Email"**
3. **View the results**:
   - Phishing probability percentage
   - Detailed analysis
   - Reasons for the decision

### Example Test Emails

#### Phishing Email (Should be flagged)
```
From: security@examp1e.com
Subject: Urgent: Verify Your Account Now
Body: Your account has been flagged for unusual activity. Click here immediately: http://fake-bank.com/verify
```

#### Legitimate Email (Should be safe)
```
From: noreply@microsoft.com
Subject: Office 365 Update Available
Body: A new update is available for your Office 365 subscription. Download from our secure portal.
```

## 🔧 Advanced Features

### Gmail Integration (Optional)
1. Place your Gmail credentials in `gmail_credentials.json`
2. The system will automatically monitor your Gmail for phishing attempts
3. View results in the web interface

### Trusted Sources Management
- Add trusted email domains and senders
- The system learns to trust legitimate businesses
- Reduces false positives for known good senders

## 📁 Project Structure

```
phish-demo/
├── app/                    # Main application code
│   ├── model.py           # AI detection engine
│   ├── api.py             # Web API endpoints
│   ├── db.py              # Database operations
│   └── trusted_sources.py # Trusted domains/senders
├── frontend/              # Web interface
│   ├── index.html         # Main webpage
│   └── static/            # CSS and JavaScript files
├── main.py                # Application entry point
└── README.md              # This file
```

## 🛠️ Troubleshooting

### Common Issues

**"uvicorn not found" error:**
```bash
# Make sure you're in a virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install uvicorn
```

**"Module not found" errors:**
```bash
pip install fastapi requests python-multipart
```

**Web page not loading:**
- Make sure the server is running
- Check that port 8000 is not blocked
- Try refreshing the page (Ctrl+F5)

**Incorrect email classifications:**
- Clear your browser cache (Ctrl+Shift+R)
- Restart the server
- Check the console for error messages

### Getting Help
- Check the console output for error messages
- Ensure all required files are present
- Verify Python version is 3.8 or higher

## 🎓 Educational Value

This project demonstrates:
- **Agentic AI concepts** in cybersecurity
- **Machine learning** for email analysis
- **Web application** development
- **Database integration** for learning
- **Real-world problem solving** in cybersecurity

## 📊 Performance

The system typically achieves:
- **High accuracy** in phishing detection
- **Low false positive rate** for legitimate emails
- **Fast processing** (under 1 second per email)
- **Adaptive learning** from user feedback

## 🔒 Security Note

This is a demonstration system. For production use:
- Implement additional security measures
- Use proper authentication
- Deploy on secure infrastructure
- Regular security updates

## 📝 License

This project is for educational purposes. Please use responsibly and in accordance with applicable laws and regulations.
