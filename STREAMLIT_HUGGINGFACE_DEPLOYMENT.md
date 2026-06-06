# Streamlit App — GitHub to HuggingFace Spaces Deployment Guide

> **Git Repo:** https://github.com/vigneshitg1cob/streamlit_huggingface.git  
> **Deployment Target:** HuggingFace Spaces (Streamlit SDK)

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Project File Structure](#2-project-file-structure)
3. [Create the Streamlit App](#3-create-the-streamlit-app)
4. [HuggingFace Space Configuration (README.md)](#4-huggingface-space-configuration-readmemd)
5. [GitHub Actions Workflow YAML](#5-github-actions-workflow-yaml)
6. [Step-by-Step Deployment Instructions](#6-step-by-step-deployment-instructions)
7. [Configure GitHub Secrets](#7-configure-github-secrets)
8. [How the Workflow Triggers](#8-how-the-workflow-triggers)
9. [Run Locally with Streamlit Server](#9-run-locally-with-streamlit-server)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Prerequisites

| Requirement | Details |
|---|---|
| Python | 3.9 or higher |
| Git | Installed and configured |
| GitHub Account | With access to the repo above |
| HuggingFace Account | Free account at huggingface.co |
| HuggingFace Space | Created under your HF username |
| HF Access Token | Write-access token from HF settings |

### Install required tools

```bash
pip install streamlit huggingface_hub
```

---

## 2. Project File Structure

```
streamlit_huggingface/
├── .github/
│   └── workflows/
│       └── deploy_to_hf.yml      # GitHub Actions workflow
├── app.py                         # Main Streamlit application
├── requirements.txt               # Python dependencies
└── README.md                      # HuggingFace Space metadata (CRITICAL)
```

---

## 3. Create the Streamlit App

### `app.py`

```python
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="My HuggingFace Streamlit App",
    page_icon="🤗",
    layout="centered",
)

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🤗 Streamlit App on HuggingFace Spaces")
st.markdown("Deployed via **GitHub Actions** → **HuggingFace Spaces**")

st.divider()

# ── Sample interactive widget ─────────────────────────────────────────────────
name = st.text_input("Enter your name", placeholder="e.g. Vignesh")
if name:
    st.success(f"Hello, **{name}**! Your app is live on HuggingFace 🚀")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("About")
    st.info(
        "This is a basic Streamlit app automatically deployed "
        "to HuggingFace Spaces using GitHub Actions."
    )
    st.markdown("**Repo:** [GitHub](https://github.com/vigneshitg1cob/streamlit_huggingface)")
```

### `requirements.txt`

```
streamlit>=1.35.0
```

> Add any additional Python packages your app needs here, one per line.

---

## 4. HuggingFace Space Configuration (`README.md`)

This file **must** be at the root of the repo. HuggingFace reads the YAML frontmatter block to configure the Space.

```markdown
---
title: Streamlit HuggingFace
emoji: 🚀
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.35.0
app_file: app.py
pinned: false
license: mit
---

# Streamlit HuggingFace App

A basic Streamlit application deployed automatically from GitHub using GitHub Actions.
```

### Frontmatter field reference

| Field | Description |
|---|---|
| `title` | Display name of your Space |
| `emoji` | Space icon shown on HuggingFace |
| `colorFrom` / `colorTo` | Gradient colours for the Space card |
| `sdk` | Must be `streamlit` |
| `sdk_version` | Must match the version in `requirements.txt` |
| `app_file` | Entry-point file (usually `app.py`) |
| `pinned` | Pin to top of your profile (`true`/`false`) |
| `license` | SPDX licence identifier |

---

## 5. GitHub Actions Workflow YAML

Create the file at `.github/workflows/deploy_to_hf.yml`:

```yaml
# ─────────────────────────────────────────────────────────────────────────────
# deploy_to_hf.yml
# Syncs the GitHub repo to HuggingFace Spaces on every push to `main`.
# ─────────────────────────────────────────────────────────────────────────────

name: Deploy to HuggingFace Spaces

on:
  push:
    branches:
      - main          # trigger on every push to main
  workflow_dispatch:  # allow manual trigger from GitHub Actions tab

jobs:
  sync-to-huggingface:
    name: Sync → HuggingFace Space
    runs-on: ubuntu-latest

    steps:
      # 1. Check out the full repo history (required for git push)
      - name: Checkout repository
        uses: actions/checkout@v4
        with:
          fetch-depth: 0    # full history needed for git LFS and force-push
          lfs: true         # pull LFS objects if any large files exist

      # 2. Configure git identity for the push
      - name: Configure git
        run: |
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git config user.name  "github-actions[bot]"

      # 3. Push to HuggingFace Spaces git endpoint
      #    Format: https://USER:TOKEN@huggingface.co/spaces/HF_USERNAME/SPACE_NAME
      - name: Push to HuggingFace Space
        env:
          HF_TOKEN: ${{ secrets.HF_TOKEN }}         # write-access HF token
          HF_USERNAME: ${{ secrets.HF_USERNAME }}   # your HuggingFace username
          HF_SPACE_NAME: ${{ secrets.HF_SPACE_NAME }} # your Space name
        run: |
          git remote add huggingface \
            https://${HF_USERNAME}:${HF_TOKEN}@huggingface.co/spaces/${HF_USERNAME}/${HF_SPACE_NAME}
          git push huggingface main --force
```

### Workflow explanation — step by step

```
Push to GitHub (main)
        │
        ▼
GitHub Actions triggered
        │
        ├─► actions/checkout@v4
        │     Clones the full repo with LFS support
        │
        ├─► Configure git
        │     Sets bot email/name for the commit
        │
        └─► git push to HuggingFace
              Adds HF remote URL (with token embedded)
              Force-pushes main branch to HF Spaces git
```

> **`--force` flag:** HuggingFace Spaces git may have auto-generated commits
> (e.g. Space rebuild logs). Force-push ensures your GitHub repo always wins.

---

## 6. Step-by-Step Deployment Instructions

### Step 1 — Create HuggingFace Space

1. Go to [huggingface.co/new-space](https://huggingface.co/new-space)
2. Fill in:
   - **Owner:** your HF username
   - **Space name:** `streamlit_huggingface` (must match `HF_SPACE_NAME` secret)
   - **SDK:** Select **Streamlit**
   - **Visibility:** Public or Private
3. Click **Create Space** — you will land on an empty Space

### Step 2 — Generate HuggingFace Access Token

1. Go to **Settings → Access Tokens** at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Click **New token**
3. Name: `github-actions-deploy`
4. Role: **Write**
5. Click **Generate token** — copy it immediately (shown only once)

### Step 3 — Clone the GitHub repo locally

```bash
git clone https://github.com/vigneshitg1cob/streamlit_huggingface.git
cd streamlit_huggingface
```

### Step 4 — Create all project files

```
streamlit_huggingface/
├── .github/workflows/deploy_to_hf.yml   ← paste YAML from Section 5
├── app.py                                ← paste code from Section 3
├── requirements.txt                      ← paste from Section 3
└── README.md                             ← paste from Section 4
```

```bash
# Create folder structure
mkdir -p .github/workflows

# Create files (use your editor or the commands below)
# Then add all files to git
git add .
git commit -m "feat: add Streamlit app with HF deployment workflow"
git push origin main
```

### Step 5 — Add GitHub Secrets (see Section 7)

### Step 6 — Trigger the workflow

Either:
- Push any commit to `main`, **or**
- Go to **Actions → Deploy to HuggingFace Spaces → Run workflow**

### Step 7 — Verify on HuggingFace

1. Visit `https://huggingface.co/spaces/YOUR_HF_USERNAME/streamlit_huggingface`
2. The Space will show **Building** → **Running** (takes ~1–3 minutes first time)
3. Click **App** tab to see your live Streamlit app

---

## 7. Configure GitHub Secrets

GitHub Secrets are encrypted environment variables injected at workflow runtime. They are **never** visible in logs.

### How to add secrets

1. Open your GitHub repo: `https://github.com/vigneshitg1cob/streamlit_huggingface`
2. Click **Settings** (top menu)
3. In the left sidebar: **Secrets and variables → Actions**
4. Click **New repository secret** for each secret below:

| Secret Name | Value | Where to get it |
|---|---|---|
| `HF_TOKEN` | Your HF write access token | huggingface.co/settings/tokens |
| `HF_USERNAME` | Your HuggingFace username | Your HF profile URL |
| `HF_SPACE_NAME` | `streamlit_huggingface` | The Space name you created |

### Secret usage in the YAML

```yaml
env:
  HF_TOKEN: ${{ secrets.HF_TOKEN }}
  HF_USERNAME: ${{ secrets.HF_USERNAME }}
  HF_SPACE_NAME: ${{ secrets.HF_SPACE_NAME }}
```

> **Security:** Never hardcode the token directly in the YAML file. Always use `secrets.*`.

---

## 8. How the Workflow Triggers

### Automatic trigger (on push)

```yaml
on:
  push:
    branches:
      - main
```

Every `git push` to `main` automatically syncs to HuggingFace.

### Manual trigger (workflow_dispatch)

```yaml
on:
  workflow_dispatch:
```

Go to **GitHub → Actions → Deploy to HuggingFace Spaces → Run workflow → Run workflow**  
Useful for redeploying without making a code change.

### Trigger on specific file changes only (optional optimisation)

```yaml
on:
  push:
    branches:
      - main
    paths:
      - 'app.py'
      - 'requirements.txt'
      - 'README.md'
```

This skips the sync if only documentation or unrelated files change.

---

## 9. Run Locally with Streamlit Server

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the Streamlit local server

```bash
streamlit run app.py
```

Streamlit will output:

```
  You can now view your Streamlit app in your browser.

  Local URL:  http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Open `http://localhost:8501` in your browser.

### Run on a custom port

```bash
streamlit run app.py --server.port 8080
```

### Run headless (no browser auto-open) on a server

```bash
streamlit run app.py --server.headless true --server.port 8501 --server.address 0.0.0.0
```

### Environment options via config

Create `.streamlit/config.toml` in the project root:

```toml
[server]
port = 8501
headless = true
address = "0.0.0.0"

[theme]
base = "dark"
primaryColor = "#7C3AED"
```

---

## 10. Troubleshooting

---

## 11. Appendix — Exact local deployment steps performed

The following documents the exact sequence of commands and actions used to replace the demo Streamlit app with the NLP sentiment app and to push the saved model (large file) to the GitHub repo using Git LFS.

### 11.1 Replace `app.py` with the NLP app

PowerShell (from the `day6/streamlit_huggingface` folder):

```powershell
Rename-Item .\app.py .\app_backup.py
Copy-Item ..\nlp_streamlit\app.py .\app.py
```

Bash/linux:

```bash
mv app.py app_backup.py
cp ../nlp_streamlit/app.py ./app.py
```

Verify the new `app.py` contains the NLP code and keep `app_backup.py` as a fallback.

### 11.2 Update `requirements.txt`

Add the model dependencies used by the NLP app, e.g.:

```
streamlit>=1.35.0
torch
transformers
huggingface_hub
```

### 11.3 Add the saved model into the repo

Copy or move the `saved_sentiment_model/` folder into the `streamlit_huggingface/` folder so the app can load the model at runtime.

### 11.4 Configure git identity (if not set)

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

### 11.5 Initial commit and push (may fail for large files)

```bash
git add app.py requirements.txt saved_sentiment_model
git commit -m "Deploy NLP sentiment app with saved sentiment model"
git pull --rebase origin main    # synchronize remote changes first
git push origin main             # may fail if a file is too large
```

If the push fails due to large files, continue with the Git LFS steps below.

### 11.6 Git LFS workflow for large model files (what we used)

1. Ensure Git LFS is installed on your system (https://git-lfs.github.com/).

```bash
git lfs install
```

2. Track the large model file(s) with Git LFS (example: `model.safetensors`):

```bash
git lfs track "saved_sentiment_model/model.safetensors"
git add .gitattributes
git add saved_sentiment_model/model.safetensors
```

3. Amend or recreate the local commit so the LFS pointer replaces the large blob. In our flow we amended the commit and then migrated history:

```bash
git commit --amend --no-edit
git lfs migrate import --include="saved_sentiment_model/model.safetensors" --include-ref=refs/heads/main
```

4. Push the rewritten branch to the remote. Because the history was rewritten, a force push is usually required. Prefer `--force-with-lease` to avoid clobbering others' work:

```bash
git push --force-with-lease origin main
```

Notes:
- `git lfs migrate import` rewrites commits locally to replace the large object with an LFS pointer; it is necessary when the large file was already committed as a normal blob.
- Use `git lfs track` before committing large objects whenever possible to avoid history rewriting.

### 11.7 Why we used `--force-with-lease`

Because we rewrote local history to swap the large blob for an LFS pointer, the local branch tip diverged from the remote. `--force-with-lease` updates the remote only if it hasn't changed since our last fetch, making it safer than `--force`.

### 11.8 Optional — Upload the model to the HuggingFace Model Hub

Instead of shipping a model folder inside the app repo, a cleaner approach is to push the model to the HuggingFace Model Hub and load it from the hub inside `app.py`:

```python
from huggingface_hub import HfApi
api = HfApi()
# create repo on the hub or use an existing one: YOUR_USERNAME/YOUR_MODEL
# then upload the folder or use `huggingface_hub` utilities
```

Quick CLI approach (upload the model folder to a model repo):

```bash
pip install huggingface_hub
hf-cli login                  # or set HF_TOKEN in env
hf_repo_create YOUR_USERNAME/YOUR_MODEL --private # or use the website
cd saved_sentiment_model
hf-cli repo create YOUR_USERNAME/YOUR_MODEL --type=model  # if needed
git init
git remote add origin https://huggingface.co/YOUR_USERNAME/YOUR_MODEL
git add .
git commit -m "Add trained model"
git push origin main
```

Then in `app.py` load from the hub:

```python
model_path = "YOUR_USERNAME/YOUR_MODEL"
tokenizer = DistilBertTokenizer.from_pretrained(model_path)
model = DistilBertForSequenceClassification.from_pretrained(model_path)
```

This avoids storing large model files inside the app repo and is recommended for production deployments.

---

## 12. Quick checklist after deployment

- [ ] Confirm the Space is building and running on HuggingFace
- [ ] Check `requirements.txt` includes `torch` and `transformers`
- [ ] Verify `app.py` loads the model successfully in the deployed Space
- [ ] (Optional) Migrate model to HuggingFace Model Hub and update `app.py`

---

## 13. Full Git command sequence (initialize → push)

Use the appropriate flow below depending on whether you are starting from a fresh local directory or cloning an existing repository.

A. Start from a fresh local project (create GitHub repo first)

1. Create a new GitHub repository on github.com (do not initialize with README/Gitignore if you plan to push an existing folder).

2. In your local project root (e.g., `day6/streamlit_huggingface`) run:

```bash
# initialize local git
git init

# add remote (replace USER/REPO with your GitHub repo)
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO.git

# configure local identity (if not set globally)
git config user.name "Your Name"
git config user.email "you@example.com"

# stage files
git add .

# initial commit
git commit -m "chore: initial commit — add Streamlit app and deployment workflow"

# push main branch (create main branch locally if needed)
git branch -M main
git push -u origin main
```

B. Start from a cloned repo (recommended if repo already exists remotely)

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPO.git
cd YOUR_REPO
# copy or move files into this folder, then
git add .
git commit -m "feat: add Streamlit app and HF deployment workflow"
git push origin main
```

C. If you are including large model files, use Git LFS (recommended before committing large files)

```bash
# install Git LFS once per machine
git lfs install

# track large patterns (example)
git lfs track "saved_sentiment_model/*.safetensors"
git add .gitattributes

# add files and commit as usual
git add saved_sentiment_model
git commit -m "chore: add saved sentiment model via Git LFS"
git push origin main
```

D. If a large file was accidentally committed (convert to LFS and rewrite history)

```bash
# track the file(s)
git lfs track "saved_sentiment_model/model.safetensors"
git add .gitattributes

# amend the commit (or create a new commit) so LFS pointer replaces blob
git commit --amend --no-edit

# rewrite history to migrate the file to LFS
git lfs migrate import --include="saved_sentiment_model/model.safetensors" --include-ref=refs/heads/main

# force-push the rewritten branch safely
git push --force-with-lease origin main
```

E. Push to HuggingFace Spaces directly (optional additional remote)

```bash
# add HuggingFace remote (HF_TOKEN can be used inline or via env variable)
git remote add huggingface https://HF_USERNAME:HF_TOKEN@huggingface.co/spaces/HF_USERNAME/HF_SPACE_NAME
git push huggingface main --force
```

Notes:
- Replace placeholders such as `YOUR_GITHUB_USERNAME`, `YOUR_REPO`, `HF_USERNAME`, `HF_TOKEN`, and `HF_SPACE_NAME` with your real values.
- When pushing large LFS objects, the first push may take longer; ensure your network connection is stable.
- Prefer `--force-with-lease` over `--force` when rewriting history to reduce risk of overwriting others' commits.


### ❌ `403 Forbidden` on git push to HuggingFace

- Confirm the `HF_TOKEN` secret has **Write** access (not Read)
- Confirm `HF_USERNAME` and `HF_SPACE_NAME` are spelled exactly as on HuggingFace (case-sensitive)
- Re-generate the token and update the GitHub secret

### ❌ Space shows "Building" for a long time

- Check the **Logs** tab inside the HuggingFace Space
- Common cause: package in `requirements.txt` fails to install
- Fix: pin the version (e.g. `streamlit==1.35.0`) and push again

### ❌ `README.md` frontmatter not detected

- The `---` delimiters must be on the **very first line** of the file
- No blank lines before the opening `---`
- Use spaces (not tabs) in the YAML block

### ❌ GitHub Actions workflow not appearing in Actions tab

- Confirm the file is at exactly `.github/workflows/deploy_to_hf.yml`
- Confirm the file is committed and pushed to `main`
- The `on:` trigger must be valid YAML (check indentation)

### ❌ `ModuleNotFoundError` in HF Space

- The missing package is not in `requirements.txt`
- Add it and push — the Space will rebuild automatically

---

## Full Workflow Diagram

```
Developer (local)
      │
      │  git push origin main
      ▼
GitHub Repository
(vigneshitg1cob/streamlit_huggingface)
      │
      │  GitHub Actions triggered
      │  .github/workflows/deploy_to_hf.yml
      ▼
GitHub Actions Runner (ubuntu-latest)
      │
      ├── actions/checkout@v4  (clone repo)
      ├── git config           (set identity)
      └── git push ──────────────────────────►  HuggingFace Spaces Git
                    https://HF_USERNAME:HF_TOKEN        │
                    @huggingface.co/spaces/...           │
                                                         │  Space rebuilds
                                                         ▼
                                              Live Streamlit App
                              https://HF_USERNAME-streamlit-huggingface.hf.space
```

---

## Quick Reference Commands

```bash
# Clone repo
git clone https://github.com/vigneshitg1cob/streamlit_huggingface.git

# Run locally
streamlit run app.py

# Push changes → auto-deploys to HuggingFace
git add .
git commit -m "update: <your message>"
git push origin main

# Manual sync to HuggingFace (if needed)
git remote add huggingface https://YOUR_HF_USERNAME:YOUR_HF_TOKEN@huggingface.co/spaces/YOUR_HF_USERNAME/streamlit_huggingface
git push huggingface main --force
```

---

*Guide generated for repo: https://github.com/vigneshitg1cob/streamlit_huggingface.git*
