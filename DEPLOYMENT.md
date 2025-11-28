# Deployment Guide for Rural Healthcare Centers

## Deployment Options

### Option 1: Local Server Deployment (Recommended for Rural Areas)

#### Hardware Requirements
- **Minimum**: Intel i5 / AMD Ryzen 5, 8GB RAM, 50GB Storage
- **Recommended**: Intel i7 / AMD Ryzen 7, 16GB RAM, 100GB SSD
- **Operating System**: Ubuntu 20.04 LTS or Windows 10/11

#### Setup Steps

1. **Install Python 3.9+**
\`\`\`bash
sudo apt update
sudo apt install python3.9 python3-pip
\`\`\`

2. **Install Node.js 18+**
\`\`\`bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs
\`\`\`

3. **Clone and setup backend**
\`\`\`bash
cd backend
pip install -r requirements.txt
python main.py &
\`\`\`

4. **Setup frontend**
\`\`\`bash
npm install
npm run build
npm start
\`\`\`

5. **Configure autostart**
Create systemd service files for automatic startup on boot.

### Option 2: Cloud Deployment (For Better Connectivity Areas)

#### Using Vercel (Frontend)
\`\`\`bash
vercel deploy --prod
\`\`\`

#### Using Railway/Render (Backend)
- Deploy FastAPI backend
- Configure environment variables
- Set up persistent storage for SQLite

### Option 3: Offline-First Deployment

For areas with very limited connectivity:

1. **Initial Setup** (requires one-time internet):
   - Download BioBERT model
   - Install all dependencies
   - Seed database with disease information

2. **Offline Operation**:
   - System runs entirely on local server
   - No internet required after setup
   - Patient data stays local

3. **Periodic Sync** (when connectivity available):
   - Update knowledge base
   - Sync anonymized statistics
   - Get system updates

## Configuration for Low-Bandwidth Environments

### Optimize Model Loading
\`\`\`python
# In biobert_model.py
model = AutoModel.from_pretrained(
    "dmis-lab/biobert-v1.1",
    local_files_only=True  # Use cached model
)
\`\`\`

### Enable Compression
\`\`\`python
# In main.py
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
\`\`\`

### Database Optimization
\`\`\`python
# Increase SQLite performance
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 10000;
\`\`\`

## Security Hardening

### 1. Enable HTTPS
\`\`\`bash
# Using Let's Encrypt
sudo apt install certbot
sudo certbot --nginx -d your-domain.com
\`\`\`

### 2. Set Up Firewall
\`\`\`bash
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
\`\`\`

### 3. Database Encryption
\`\`\`python
# Add to database.py
import sqlite3
from sqlcipher3 import dbapi2 as sqlcipher

conn = sqlcipher.connect('medical_assistant.db')
conn.execute("PRAGMA key='your-encryption-key'")
\`\`\`

### 4. Environment Variables
\`\`\`bash
# Create .env file
export DATABASE_URL="sqlite:///medical_assistant.db"
export ENCRYPTION_KEY="your-secret-key"
export API_PORT=8000
\`\`\`

## Backup Strategy

### Automated Daily Backups
\`\`\`bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d)
cp medical_assistant.db backups/backup_$DATE.db
# Keep only last 30 days
find backups/ -name "backup_*.db" -mtime +30 -delete
\`\`\`

### Schedule with cron
\`\`\`bash
crontab -e
# Add: 0 2 * * * /path/to/backup.sh
\`\`\`

## Monitoring & Maintenance

### Health Checks
\`\`\`bash
# Check backend status
curl http://localhost:8000/health

# Check database size
du -h medical_assistant.db

# Monitor system resources
htop
\`\`\`

### Log Management
\`\`\`python
# Add to main.py
import logging

logging.basicConfig(
    filename='medical_assistant.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
\`\`\`

## Training for Healthcare Workers

### Initial Training (2-3 hours)
1. System overview and capabilities
2. Patient registration process
3. Entering symptoms and vital signs
4. Interpreting diagnosis results
5. When to refer to specialists
6. Privacy and data handling

### Ongoing Support
- Quick reference guide (printed)
- Video tutorials in local languages
- Phone support hotline
- Monthly refresher sessions

## Compliance & Legal

### Data Protection
- Patient consent forms
- Data retention policies
- Access control logs
- Incident response plan

### Medical Compliance
- Not a replacement for clinical judgment
- Always document manual reviews
- Report system errors
- Regular accuracy audits

## Performance Tuning

### For Slower Hardware
\`\`\`python
# Reduce BioBERT batch size
# Use CPU optimization flags
import torch
torch.set_num_threads(2)
\`\`\`

### For Multiple Concurrent Users
\`\`\`bash
# Use Gunicorn with workers
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
\`\`\`

## Troubleshooting Common Issues

### Issue: Model takes too long to load
**Solution**: Pre-load model during system boot

### Issue: Database locks
**Solution**: Enable WAL mode in SQLite

### Issue: Out of memory
**Solution**: Reduce model size or add swap space

### Issue: Network timeouts
**Solution**: Increase timeout settings, enable offline cache

## Update Procedure

1. Backup current database
2. Test updates on separate machine
3. Deploy during low-usage hours
4. Verify all features working
5. Train staff on new features

---

**For deployment support, contact your system administrator**
