# chessacademy-content

Static content repository for **ChessAcademy** lesson packs, validated with `python-chess` and published as plain JSON files alongside a read-only catalog page.

## Link to Paste in ChessAcademy

Once GitHub Pages is enabled, copy this link into your ChessAcademy app (replace `<your-github-username>` with your GitHub username):

```text
https://<your-github-username>.github.io/chessacademy-content/manifest.json
```

Website preview URL:

```text
https://<your-github-username>.github.io/chessacademy-content/
```

## Structure

- `manifest.json` — Schema v1 index of all available packs (`title`, `level`, `size`, `sha256`, and lesson summaries)
- `packs/` — Lesson pack JSON files (includes `intermediate-1.json` with lessons on pins, forks, and back-rank mistakes)
- `schema/README.md` — Pack format specification for authoring new packs
- `tools/validate.py` — Validates every FEN, SAN move, and required field, then updates `manifest.json`
- `index.html` — Read-only dark catalog page listing packs and lesson previews
- `.github/workflows/deploy.yml` — Runs `validate.py` on every push and deploys to GitHub Pages

## Adding a New Pack

### Option A: Directly on GitHub.com (no Python setup needed)
1. Ask Claude to generate a new `.json` pack using `schema/README.md` (for example, `endgames-1.json`).
2. Open the **`packs/`** folder in your GitHub repository, click **Add file → Create new file** (or **Upload files**), paste/upload the file, and click **Commit changes**.
3. GitHub Actions automatically runs `tools/validate.py`, updates `manifest.json`, and republishes the site.

### Option B: Locally via Terminal
1. Create a new JSON file inside `packs/` following `schema/README.md`.
2. Install `python-chess` if you do not already have it:
   ```bash
   pip install python-chess
   ```
3. Run the validator to verify every FEN, move, and required field and automatically update `manifest.json`:
   ```bash
   python tools/validate.py
   ```
4. Commit and push to `main`:
   ```bash
   git add packs/ manifest.json
   git commit -m "Add endgames-1 lesson pack"
   git push origin main
   ```

## Hosting & URLs

### GitHub Pages (default)
In your GitHub repository, open **Settings → Pages** and set **Source** to **GitHub Actions**. Every push to `main` validates all packs and deploys the static folder automatically.

### Firebase Hosting (optional later)
The exact same root folder can be deployed to Firebase Hosting with zero code changes—run `firebase init hosting`, set `"public": "."` in `firebase.json` (ignoring `tools/`, `schema/`, and `.github/` if desired), and run `firebase deploy`.
