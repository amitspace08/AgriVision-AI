# Production Deployment Guide: AgriVision AI

This guide details how to host and deploy the AgriVision AI system in a production environment using **Render** (Backend), **Vercel** (Frontend), **MongoDB Atlas** (Database), and **Cloudinary** (Media Storage).

---

## 1. Database Setup: MongoDB Atlas
1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) and sign up for a free account.
2. Create a new project and provision a **Free Shared Cluster (M0)** in your preferred region.
3. Under **Database Access**, create a database user with a username and secure password (choose password-based authentication).
4. Under **Network Access**, click **Add IP Address** and choose **Allow Access from Anywhere (0.0.0.0/0)** since Render servers use dynamic IP allocations.
5. Go to your cluster dashboard, click **Connect**, select **Drivers** (Python), and copy the SRV connection string:
   ```text
   mongodb+srv://<username>:<password>@cluster0.xxxx.mongodb.net/?retryWrites=true&w=majority
   ```
6. Replace `<username>` and `<password>` with your database user credentials. Note this URI for the backend settings.

---

## 2. Image Storage: Cloudinary
1. Register for a free account on [Cloudinary](https://cloudinary.com/).
2. On your Cloudinary Console, locate your **Product Environment Credentials**:
   * **Cloud Name** (e.g. `dpxxxxxxx`)
   * **API Key** (e.g. `784512965412354`)
   * **API Secret** (e.g. `_ABcdEfGhIjKlMnOpQrStUvWxYz`)
3. Note down these three variables. They will be used by the backend to store scanned leaf images.

---

## 3. Backend Deployment: Render
1. Go to [Render](https://render.com/) and register with your GitHub account.
2. Click **New +** and choose **Web Service**. Connect your AgriVision AI GitHub repository.
3. Configure the following settings for the web service:
   * **Name**: `agrivision-backend`
   * **Root Directory**: `backend`
   * **Language/Runtime**: `Python`
   * **Build Command**: `pip install -r requirements.txt`
   * **Start Command**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:$PORT`
4. Expand the **Environment Variables** section and add the following keys:
   * `MONGODB_URL`: *Your MongoDB Atlas connection URI string*
   * `DATABASE_NAME`: `agrivision_ai`
   * `JWT_SECRET`: *A secure random string (e.g., `4a5f6e...` generated using openssl)*
   * `JWT_ALGORITHM`: `HS256`
   * `ACCESS_TOKEN_EXPIRE_MINUTES`: `1440` (1 day token life)
   * `CLOUDINARY_CLOUD_NAME`: *Your Cloudinary cloud name*
   * `CLOUDINARY_API_KEY`: *Your Cloudinary API key*
   * `CLOUDINARY_API_SECRET`: *Your Cloudinary API secret*
   * `CORS_ORIGINS`: *Your Vercel URL (e.g. `https://agrivision.vercel.app` - you can update this after Vercel completes deployment)*
5. Click **Create Web Service**. Render will install the packages, verify the ML CPU engine, and host the API. Note your Render app service URL (e.g., `https://agrivision-backend.onrender.com`).

---

## 4. Frontend Deployment: Vercel
1. Sign up on [Vercel](https://vercel.com/) and link your GitHub account.
2. Click **Add New** -> **Project** and import your AgriVision AI repository.
3. Configure the project settings:
   * **Framework Preset**: `Vite`
   * **Root Directory**: `frontend`
4. Expand the **Environment Variables** section and register the API connection key:
   * `VITE_API_URL`: `https://agrivision-backend.onrender.com/api` (Replace with your actual Render URL)
5. Click **Deploy**. Vercel will process your assets, compile the code utilizing `vercel.json` rewrite paths, and deploy the application.
6. Once deployed, copy your Vercel URL and add it to the `CORS_ORIGINS` environment variables in your Render backend settings to allow secure browser API calls.
