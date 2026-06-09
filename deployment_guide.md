# Deployment & Hosting Guide

This guide details how to deploy the **Domain Intelligence RAG** application to production or cloud hosting environments.

---

## Option 1: Run Locally using Docker Compose

If you have Docker and Docker Compose installed on your system, you can spin up the full backend and frontend isolated ecosystem in one command.

1. Ensure your `.env` contains your `GOOGLE_API_KEY`:
   ```env
   GOOGLE_API_KEY="AIzaSy..."
   ```
2. Build and run the containers:
   ```bash
   docker-compose up --build
   ```
3. Access the interfaces:
   - **Streamlit Frontend Dashboard**: `http://localhost:8501`
   - **FastAPI API Documentation**: `http://localhost:8000/docs`

---

## Option 2: Deploy to Render (Single Container Service)

Render is a cloud hosting provider where you can deploy web services directly from GitHub. Using our unified `Dockerfile` and `start.sh`, we can run both services in a single Render Web Service (saving costs!).

### Steps:
1. Push your repository to **GitHub**.
2. Log in to [Render](https://render.com) and click **New > Web Service**.
3. Connect your GitHub repository.
4. Set the following configurations:
   - **Runtime**: `Docker`
   - **Plan**: `Free` or higher
5. Add the following **Environment Variables** in the Render settings panel:
   - `GOOGLE_API_KEY`: `your-gemini-api-key`
   - `GEMINI_MODEL`: `gemini-1.5-flash`
   - `API_URL`: `http://localhost:8000` (Since they run inside the same container instance, they can communicate via localhost!).
6. Click **Deploy Web Service**.
7. Once successfully deployed, your app will be hosted online on Render's subdomain (Streamlit UI runs on port 8501, which Render routes to by default).

---

## Option 3: Deploy to Hugging Face Spaces (Docker Space)

Hugging Face Spaces is a free hosting platform for AI applications.

### Steps:
1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/spaces).
2. Choose **Docker** as the SDK.
3. Select **Blank** template.
4. Clone the Hugging Face repository or commit the project files directly to it.
5. In your project, modify the `start.sh` or the `Dockerfile` to expose port `7860` instead of `8501` (Hugging Face expects the web application to run on port `7860`).
   - *Example change in `Dockerfile`*: `EXPOSE 7860`
   - *Example change in `start.sh`*: `python -m streamlit run ui/app.py --server.port 7860 --server.address 0.0.0.0`
6. Go to **Settings** in your Space dashboard and add your `GOOGLE_API_KEY` under **Repository secrets**.
7. Hugging Face will automatically build your Docker container and host the UI online!

---

## Option 4: Deploy Frontend to Streamlit Community Cloud

If you want to host only the Streamlit frontend for free:

### Steps:
1. Deploy your FastAPI backend to a public hosting provider (e.g. Render Web Service) to get a public URL like `https://domain-rag-api.onrender.com`.
2. Push the code to **GitHub**.
3. Log in to [Streamlit Share](https://share.streamlit.io/).
4. Click **New App**, select your repo, branch, and set the entrypoint path to `ui/app.py`.
5. Under **Advanced Settings**, add:
   - `API_URL`: `https://domain-rag-api.onrender.com` (your hosted FastAPI endpoint).
6. Click **Deploy**. Your Streamlit dashboard will be live and call your hosted API!
