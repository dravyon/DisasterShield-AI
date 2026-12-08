# Deploy DisasterShield AI

This app can be hosted on Streamlit Community Cloud. It reads its rainfall data, model, and metrics from files in this repository, so the `.gitignore` deliberately includes those required files and excludes the local virtual environment and generated ZIPs.

## 1. Choose who can view the app

- **Public:** anyone with the app URL can view it, and public Community Cloud apps may be indexed by search engines. The GitHub repository can also be public, so its source code and bundled rainfall data are visible.
- **Private:** keep the GitHub repository private and deploy a private app. Invite your faculty member as a viewer from Community Cloud; they will need to sign in. Community Cloud currently allows one private app per workspace.

The app contains public rainfall data and no credentials. Do not add `.streamlit/secrets.toml`, passwords, or API keys to GitHub.

## 2. Create an empty GitHub repository

On GitHub, create a repository named `DisasterShield-AI`. Choose public or private using the options above. Create it without a README, license, or `.gitignore`, because this folder already contains project files.

## 3. Send the project files to GitHub

In VS Code, open this extracted project folder and choose **Terminal → New Terminal**. Run these commands from the folder that contains `app.py`:

```powershell
git init
git add .
git status --short
```

Before continuing, check the staged file list. It should include `data/raw/daily_rainfall.csv`, `data/processed/daily_features.csv`, `models/baseline.joblib`, and `outputs/baseline_metrics.json`. It should not include `.venv`, `secrets.toml`, ZIP archives, or logs.

Then commit and push. Replace the example account name with your GitHub username and use the repository URL shown by GitHub:

```powershell
git config user.name "YOUR NAME"
git config user.email "YOUR VERIFIED OR GITHUB NOREPLY EMAIL"
git commit -m "Prepare DisasterShield AI for deployment"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/DisasterShield-AI.git
git push -u origin main
```

The first two commands set the author identity for this repository only. Use an email address you have verified in GitHub; your GitHub noreply address is an option if you do not want your personal email shown in the commit.

Git may open a browser window for GitHub sign-in. Never paste a password or access token into chat or into the project files.

## 4. Deploy from Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with the GitHub account that owns the repository.
2. Choose **Create app**, then select the `DisasterShield-AI` repository and the `main` branch.
3. Set the app file path to `app.py`.
4. In **Advanced settings**, select Python 3.12 (the current Community Cloud default and supported baseline for this project).
5. Choose a subdomain if you want a memorable URL, then deploy.

The app has no secrets to enter. The first build may take several minutes while dependencies install. If it fails, open the app's **Manage app** logs and read the first traceback.

## 5. Check the deployed site

Open the app URL and click several **Open…** links on Project guide. Check the overview, map, data checks, model results, and report pages. The map background needs an internet connection. Remember: the model is an exploratory next-day heavy-rain study, not a flood forecast or warning system.

## Notes

- Updates pushed to the selected GitHub branch trigger an app redeploy.
- The app needs the bundled data and model files, which are approximately 38 MB together. Do not remove them from the repository unless the app is changed to download or rebuild them another way.
- Official instructions: [deploy an app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), and [app privacy](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app).
