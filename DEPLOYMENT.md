# 🚀 Deployment Guide for Table Data Extractor

This guide covers deploying the Table Data Extractor application to various platforms.

## Table of Contents
- [Streamlit Cloud (Recommended)](#streamlit-cloud-recommended)
- [GitHub Setup](#github-setup)
- [Docker Deployment](#docker-deployment)
- [Heroku Deployment](#heroku-deployment)
- [AWS/GCP/Azure](#cloud-platforms)
- [Security Best Practices](#security-best-practices)

## Streamlit Cloud (Recommended)

Streamlit Cloud offers free hosting for public apps and is the easiest deployment method.

### Prerequisites
- GitHub account
- Streamlit Cloud account (free at share.streamlit.io)
- Repository with the application

### Step-by-Step Deployment

#### 1. Prepare Your GitHub Repository

Ensure your repository has these files:
```
read-table-millie/
├── app.py                 # Main application
├── requirements.txt       # Python dependencies
├── packages.txt          # System dependencies (for Tesseract)
├── .streamlit/
│   └── config.toml       # Streamlit configuration
├── extractors/           # Extraction modules
├── README.md             # Documentation
├── LICENSE               # License file
└── .gitignore           # Ignore sensitive files
```

#### 2. Create Streamlit Cloud Account

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign up with your GitHub account
3. Authorize Streamlit to access your repositories

#### 3. Deploy Your App

1. Click **"New app"** in Streamlit Cloud dashboard
2. Select your repository and branch
3. Set main file path: `app.py`
4. Click **"Advanced settings"**

#### 4. Configure Secrets (Important!)

In Advanced settings, add your secrets:

```toml
# Secrets format (TOML)
ANTHROPIC_API_KEY = "sk-ant-api03-..."
OPENAI_API_KEY = "sk-proj-..."
AI_PROVIDER = "claude"
```

⚠️ **Never commit API keys to your repository!**

#### 5. Deploy

1. Click **"Deploy"**
2. Wait 2-5 minutes for deployment
3. Your app will be available at: `https://[yourapp].streamlit.app`

### Managing Your Deployment

#### Update App
- Push changes to GitHub
- Streamlit Cloud auto-deploys from main branch

#### View Logs
- Click "Manage app" → "Logs"
- Useful for debugging issues

#### Custom Domain (Paid Feature)
- Available with Streamlit for Teams
- Configure in app settings

## GitHub Setup

### Repository Structure

```bash
# Create repository
git init
git add .
git commit -m "Initial commit"

# Add remote
git remote add origin https://github.com/yourusername/read-table-millie.git
git push -u origin main
```

### GitHub Actions (Optional)

Create `.github/workflows/test.yml` for automated testing:

```yaml
name: Test Application

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        sudo apt-get install tesseract-ocr
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python -m pytest tests/
```

## Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run app
CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.enableCORS=false", \
     "--server.enableXsrfProtection=true"]
```

### Build and Run

```bash
# Build image
docker build -t table-extractor .

# Run container
docker run -p 8501:8501 \
  -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  table-extractor

# Or with docker-compose
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

Run with: `docker-compose up -d`

## Heroku Deployment

### Setup Files

Create `setup.sh`:

```bash
mkdir -p ~/.streamlit/

echo "\
[general]\n\
email = \"your-email@domain.com\"\n\
" > ~/.streamlit/credentials.toml

echo "\
[server]\n\
headless = true\n\
enableCORS=false\n\
port = $PORT\n\
" > ~/.streamlit/config.toml
```

Create `Procfile`:

```
web: sh setup.sh && streamlit run app.py
```

Create `runtime.txt`:

```
python-3.11.0
```

### Deploy to Heroku

```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-app-name

# Add buildpacks
heroku buildpacks:add --index 1 https://github.com/heroku/heroku-buildpack-apt
heroku buildpacks:add --index 2 heroku/python

# Create Aptfile for Tesseract
echo "tesseract-ocr" > Aptfile
echo "tesseract-ocr-eng" >> Aptfile

# Set config vars
heroku config:set ANTHROPIC_API_KEY=your_key
heroku config:set OPENAI_API_KEY=your_key

# Deploy
git push heroku main
```

## Cloud Platforms

### AWS EC2

```bash
# Launch EC2 instance (Ubuntu 22.04)
# SSH into instance

# Install dependencies
sudo apt update
sudo apt install -y python3-pip tesseract-ocr nginx

# Clone repository
git clone https://github.com/yourusername/read-table-millie.git
cd read-table-millie

# Install Python packages
pip3 install -r requirements.txt

# Run with systemd
sudo nano /etc/systemd/system/streamlit.service
```

Systemd service file:
```ini
[Unit]
Description=Streamlit App
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/read-table-millie
Environment="PATH=/home/ubuntu/.local/bin:/usr/bin"
Environment="ANTHROPIC_API_KEY=your_key"
ExecStart=/home/ubuntu/.local/bin/streamlit run app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### Google Cloud Run

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT-ID/table-extractor

# Deploy to Cloud Run
gcloud run deploy --image gcr.io/PROJECT-ID/table-extractor \
  --platform managed \
  --port 8501 \
  --memory 2Gi \
  --set-env-vars "ANTHROPIC_API_KEY=key,OPENAI_API_KEY=key"
```

### Azure Container Instances

```bash
# Create container instance
az container create \
  --resource-group myResourceGroup \
  --name table-extractor \
  --image yourdockerhub/table-extractor \
  --ports 8501 \
  --environment-variables \
    ANTHROPIC_API_KEY=key \
    OPENAI_API_KEY=key
```

## Security Best Practices

### 1. API Key Management

**Never commit API keys!**

Use environment variables or secret management:
- Streamlit Cloud: Secrets management
- Docker: Environment variables
- Cloud: Secret Manager services

### 2. File Upload Security

Add to `app.py`:
```python
# Limit file size
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Validate file type
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

def validate_file(file):
    if file.size > MAX_FILE_SIZE:
        raise ValueError("File too large")
    if not file.name.split('.')[-1].lower() in ALLOWED_EXTENSIONS:
        raise ValueError("Invalid file type")
```

### 3. Rate Limiting

For production, implement rate limiting:
```python
from datetime import datetime, timedelta
import streamlit as st

def check_rate_limit(user_id, max_requests=10, window_minutes=60):
    if 'requests' not in st.session_state:
        st.session_state.requests = {}
    
    now = datetime.now()
    user_requests = st.session_state.requests.get(user_id, [])
    
    # Remove old requests
    user_requests = [r for r in user_requests 
                    if now - r < timedelta(minutes=window_minutes)]
    
    if len(user_requests) >= max_requests:
        return False
    
    user_requests.append(now)
    st.session_state.requests[user_id] = user_requests
    return True
```

### 4. HTTPS Configuration

Always use HTTPS in production:
- Streamlit Cloud: Automatic
- Self-hosted: Use nginx with Let's Encrypt

### 5. Authentication (Optional)

For private deployments, add authentication:

```python
import streamlit_authenticator as stauth

# Configure authentication
names = ['User One', 'User Two']
usernames = ['user1', 'user2']
passwords = ['pass1', 'pass2']

hashed_passwords = stauth.Hasher(passwords).generate()

authenticator = stauth.Authenticate(
    names, usernames, hashed_passwords,
    'cookie_name', 'signature_key', cookie_expiry_days=30
)

name, authentication_status, username = authenticator.login('Login', 'main')

if authentication_status:
    # Your app here
    pass
elif authentication_status == False:
    st.error('Username/password is incorrect')
```

## Monitoring

### Add Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Log extractions
logger.info(f"Extraction started: {file_name}, method: {method}")
```

### Health Checks

Add endpoint for monitoring:
```python
@st.cache_data
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }
```

## Troubleshooting Deployment

### Common Issues

1. **Tesseract not found**
   - Ensure packages.txt includes tesseract-ocr
   - For Docker, install in Dockerfile

2. **Memory errors**
   - Increase memory allocation
   - Implement file size limits

3. **API key errors**
   - Check secret configuration
   - Verify key format

4. **Port binding issues**
   - Ensure port 8501 is available
   - Check firewall settings

5. **Module import errors**
   - Verify requirements.txt is complete
   - Check Python version compatibility

### Debug Mode

Enable debug logging:
```python
import os
os.environ['STREAMLIT_LOG_LEVEL'] = 'debug'
```

## Performance Optimization

### Caching

Use Streamlit's caching:
```python
@st.cache_data
def load_model():
    # Load once, reuse
    return model

@st.cache_resource
def init_extractor(api_key):
    return AIVisionExtractor(api_key)
```

### Concurrent Processing

For multiple tables:
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=3) as executor:
    results = executor.map(extract_table, tables)
```

## Cost Optimization

### Minimize API Calls
- Use Hybrid mode
- Cache results
- Batch similar documents

### Free Tier Limits
- Streamlit Cloud: 1 free public app
- Heroku: 550 dyno hours/month
- Google Cloud Run: 2M requests/month

## Support

For deployment issues:
1. Check logs first
2. Review documentation
3. Open GitHub issue with:
   - Deployment platform
   - Error messages
   - Configuration (without secrets)

---

*Last Updated: January 2025*