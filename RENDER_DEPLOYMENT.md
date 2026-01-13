# 🚀 Render Deployment Guide

This guide will help you deploy the SourceTrace PPT Generator to Render in under 10 minutes.

## Prerequisites

- GitHub account
- Render account (free tier works)
- OpenAI API key

## Step 1: Push to GitHub

1. **Initialize Git** (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - SourceTrace PPT Generator"
   ```

2. **Create a new repository** on GitHub:
   - Go to https://github.com/new
   - Name it `sourcetrace-ppt-tool`
   - Don't initialize with README (we already have files)

3. **Push your code**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/sourcetrace-ppt-tool.git
   git branch -M main
   git push -u origin main
   ```

## Step 2: Deploy to Render

1. **Go to Render Dashboard**:
   - Visit https://dashboard.render.com
   - Click **"New +"** → **"Blueprint"**

2. **Connect GitHub Repository**:
   - Select your `sourcetrace-ppt-tool` repository
   - Render will automatically detect the `render.yaml` file

3. **Configure Environment Variables**:
   - Render will prompt you to add the `OPENAI_API_KEY`
   - Paste your OpenAI API key
   - Click **"Apply"**

4. **Deploy**:
   - Render will start building both services
   - **Backend**: 10-15 minutes (first build only!)
   - **Frontend**: 2-3 minutes
   - Future deploys will be much faster (2-5 minutes)

## Step 3: Access Your Application

Once deployed, Render will provide you with URLs:
- **Frontend**: `https://sourcetrace-frontend.onrender.com`
- **Backend**: `https://sourcetrace-backend.onrender.com`

The frontend will automatically connect to the backend via the environment variable.

## Step 4: Test the Deployment

1. Open the frontend URL
2. Upload a PDF or paste a URL
3. Ask questions and generate outputs

## Troubleshooting

### Build Fails
- Check the build logs in Render dashboard
- Ensure all dependencies are in `requirements.txt` and `package.json`

### Backend Crashes
- Check if `OPENAI_API_KEY` is set correctly
- View logs in Render dashboard

### Frontend Can't Connect to Backend
- Verify the `NEXT_PUBLIC_API_BASE` environment variable is set
- Check CORS settings in `main.py`

## Cost Optimization

**Free Tier Limits**:
- Backend: 512MB RAM (might be tight for ML workloads)
- Spins down after 15 minutes of inactivity
- 750 hours/month free

**Upgrade Recommendations**:
- If you see memory errors, upgrade backend to **Starter ($7/month)** with 512MB → 2GB RAM
- Frontend can stay on free tier

## Next Steps

- **Custom Domain**: Add your own domain in Render settings
- **Auto-Deploy**: Every push to `main` branch will trigger a new deployment
- **Monitoring**: Use Render's built-in metrics and logs

---

**Need Help?** Check the [Render Documentation](https://render.com/docs) or the project README.
