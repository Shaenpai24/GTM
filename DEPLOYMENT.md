# Deployment Guide: Digital Twin Reactor Monitor

This guide covers multiple deployment options for your GTM application.

---

## Option 1: Render (Recommended - Free Tier Available)

### Steps:

1. **Create a GitHub Repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Digital Twin Reactor Monitor"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/gtm-reactor-monitor.git
   git push -u origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect the configuration from `render.yaml`
   - Click "Create Web Service"
   - Wait 3-5 minutes for deployment

3. **Access Your App**
   - URL will be: `https://gtm-reactor-monitor.onrender.com`

### Render Configuration (Auto-detected):
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`
- **Environment**: Python 3.11

---

## Option 2: Railway (Fast & Easy)

### Steps:

1. **Push to GitHub** (same as above)

2. **Deploy on Railway**
   - Go to [railway.app](https://railway.app)
   - Click "Start a New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway auto-detects Python and uses `railway.json`
   - Click "Deploy"

3. **Generate Domain**
   - Go to Settings → Generate Domain
   - Your app will be live at: `https://YOUR_APP.up.railway.app`

---

## Option 3: Heroku (Classic Platform)

### Steps:

1. **Install Heroku CLI**
   ```bash
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Login and Create App**
   ```bash
   heroku login
   heroku create gtm-reactor-monitor
   ```

3. **Deploy**
   ```bash
   git push heroku main
   ```

4. **Open App**
   ```bash
   heroku open
   ```

---

## Option 4: PythonAnywhere (Simple Hosting)

### Steps:

1. **Sign up** at [pythonanywhere.com](https://www.pythonanywhere.com)

2. **Upload Files**
   - Use the Files tab to upload your project
   - Or clone from GitHub

3. **Create Virtual Environment**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.11 gtm-env
   pip install -r requirements.txt
   ```

4. **Configure Web App**
   - Go to Web tab → Add a new web app
   - Choose Flask
   - Set source code path: `/home/YOUR_USERNAME/gtm-reactor-monitor`
   - Set WSGI file to point to `app.py`

5. **Reload and Access**
   - Click "Reload"
   - Visit: `https://YOUR_USERNAME.pythonanywhere.com`

---

## Option 5: DigitalOcean App Platform

### Steps:

1. **Push to GitHub** (same as above)

2. **Deploy on DigitalOcean**
   - Go to [cloud.digitalocean.com/apps](https://cloud.digitalocean.com/apps)
   - Click "Create App"
   - Connect GitHub repository
   - DigitalOcean auto-detects Python
   - Set run command: `gunicorn app:app`
   - Click "Launch App"

---

## Option 6: Google Cloud Run (Containerized)

### Steps:

1. **Create Dockerfile** (already provided below)

2. **Deploy**
   ```bash
   gcloud run deploy gtm-reactor-monitor \
     --source . \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

---

## Option 7: AWS Elastic Beanstalk

### Steps:

1. **Install EB CLI**
   ```bash
   pip install awsebcli
   ```

2. **Initialize and Deploy**
   ```bash
   eb init -p python-3.11 gtm-reactor-monitor
   eb create gtm-reactor-env
   eb open
   ```

---

## Quick Deploy Commands (After Git Setup)

### For Render:
```bash
# Just push to GitHub, then connect on Render dashboard
git push origin main
```

### For Railway:
```bash
# Install Railway CLI
npm i -g @railway/cli
railway login
railway init
railway up
```

### For Heroku:
```bash
heroku create
git push heroku main
heroku open
```

---

## Environment Variables (if needed)

Most platforms don't require environment variables for this app, but if you want to customize:

```bash
FLASK_ENV=production
PORT=5000
```

Set these in your platform's dashboard under Settings → Environment Variables.

---

## Troubleshooting

### Issue: App crashes on startup
**Solution**: Check that `gunicorn` is in `requirements.txt`

### Issue: NumPy/SciPy installation fails
**Solution**: Most platforms have pre-built wheels. If not, add build dependencies:
```
numpy>=2.0.0
scipy>=1.14.0
```

### Issue: Port binding error
**Solution**: Ensure your app binds to `0.0.0.0` and uses `PORT` env variable:
```python
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
```

---

## Recommended: Render (Free Tier)

**Why Render?**
- ✓ Free tier available
- ✓ Auto-deploys from GitHub
- ✓ HTTPS included
- ✓ Easy configuration
- ✓ Good for demos and portfolios

**Limitations:**
- Free tier spins down after 15 min of inactivity
- First request after spin-down takes ~30 seconds

---

## Performance Notes

- **Cold Start**: 2-5 seconds (first request)
- **Warm Response**: <500ms
- **Memory Usage**: ~200MB
- **Recommended Instance**: 512MB RAM minimum

---

## Next Steps After Deployment

1. Test both "Run Analysis" and "Inject Fault" buttons
2. Share the URL with your faculty/peers
3. Consider adding authentication if needed
4. Monitor usage in platform dashboard

---

**Need help?** Check platform-specific docs:
- [Render Docs](https://render.com/docs)
- [Railway Docs](https://docs.railway.app)
- [Heroku Docs](https://devcenter.heroku.com)
