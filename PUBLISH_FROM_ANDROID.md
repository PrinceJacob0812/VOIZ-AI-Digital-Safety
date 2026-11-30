# Publish VOIZ from an Android phone (GitHub Codespaces)

1. Open https://github.com/new in Chrome and create a **public** repository named `voiz-ai-digital-safety`. Do not add a README or license (the project already includes both).
2. Open the new repository, choose **Code → Codespaces → Create codespace on main**.
3. In Codespaces, open the Explorer and use **Upload Files** to upload `VOIZ_Round2_Submission.zip` from your phone.
4. In the Codespaces terminal, run:

```bash
unzip -o VOIZ_Round2_Submission.zip
cp -a voiz/. .
rm -rf voiz VOIZ_Round2_Submission.zip
git add .
git commit -m "Build VOIZ voice-first digital safety prototype"
git push origin main
```

5. Confirm `docker-compose.yml` is visible at the repository root. In the Codespaces terminal run:

```bash
docker compose up --build
```

6. If Docker is unavailable in your Codespaces plan/session, do not claim it passed. Keep the repo public and use another Docker-capable environment for the clean-start test.
7. Upload `VOIZ_Pitch_Deck.pdf` as the pitch deck in the competition form.
8. Record and upload a public or unlisted YouTube demo (3 minutes maximum). Use `docs/DEMO_SCRIPT.md`.

**Important:** Do not paste API keys or secrets into GitHub. VOIZ starts without a `.env` file.
