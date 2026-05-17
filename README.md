# PDF Forge – PDF Merger App

A clean, privacy-first PDF merging web application. Upload multiple PDFs, drag to reorder, name your output, shows summary of the merged pdf and download the merged result. Files are **never stored** after download.

## Project Structure

```
pdf-merger/
├── app.py                  # Flask backend
├── templates/
│   └── index.html          # Frontend UI
├── requirements.txt
├── Procfile                # For Render / Railway
├── render.yaml             # Render auto-deploy config
└── .gitignore
```

## Run Locally

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# Open http://localhost:5000
```

---

## Deploy for Free on the Internet

### Option A — Render.com (Recommended, Easiest)

1. Push this project to a GitHub repository.
2. Go to https://render.com and sign up for free.
3. Click **New → Web Service** and connect your GitHub repo.
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
   - **Plan:** Free
5. Click **Create Web Service**. Render will build and deploy automatically.
6. Your app will be live at `https://your-app-name.onrender.com`

> ⚠️ Free tier spins down after 15 min of inactivity. First request after idle takes ~30 s to wake up.

---

### Option B — Railway.app

1. Push to GitHub.
2. Go to https://railway.app and sign in with GitHub.
3. Click **New Project → Deploy from GitHub Repo**.
4. Select your repo. Railway auto-detects Python.
5. Add environment variable: `PORT=5000` (Railway injects this automatically).
6. Your app deploys instantly.

> Free tier gives $5/month credit — plenty for a personal tool.

---

### Option C — Koyeb (Always-free tier)

1. Push to GitHub.
2. Go to https://www.koyeb.com and sign up.
3. Click **Create App → GitHub**.
4. Set run command: `gunicorn app:app --bind 0.0.0.0:8000 --workers 2`
5. Set port to **8000**.
6. Deploy — Koyeb's free tier never sleeps.

---

### Option D — PythonAnywhere (Free, no sleep)

1. Sign up at https://www.pythonanywhere.com (free account).
2. Open a **Bash console** and run:
   ```bash
   git clone https://github.com/YOUR_USERNAME/pdf-merger.git
   cd pdf-merger
   pip install -r requirements.txt
   ```
3. Go to **Web → Add a new web app → Flask**.
4. Set source code directory to `/home/yourusername/pdf-merger`.
5. Set WSGI file to point to `app` in `app.py`.
6. Click **Reload**. Your app is live at `yourusername.pythonanywhere.com`.

> Free tier: 512 MB storage, 1 web app, always-on (no sleeping).

---

## Privacy & Security Notes

- Uploaded PDFs are saved to `/tmp` and deleted immediately after merging.
- The merged PDF is deleted **10 seconds after** the download starts.
- No database, no user accounts, no logs of your files.
- All processing happens on the server in memory as much as possible.
