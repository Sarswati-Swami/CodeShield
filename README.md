# CodeShield
<<<<<<< HEAD

CodeShield is a Flask application for reviewing Python and Java source code. It combines code-quality checks with security analysis, enriches findings with secure-coding guidance, and stores inspection reports in PostgreSQL.

## Features

- Upload a `.py` or `.java` file, or paste source code into the web form.
- Run code-quality and security analyzers for the selected language.
- View findings and severity summaries on a per-analysis dashboard.
- Use ChromaDB and sentence-transformer embeddings for retrieval-based recommendations.

## Requirements

- Python 3.10 or later
- PostgreSQL
- Java for the Java analysis tools
- Windows for the bundled `.bat` analyzer launchers; configure compatible tool paths to run on other platforms

## Setup

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install Python dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Create a PostgreSQL database named `ai_code_review` (or choose another name), then copy the example environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

   Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in `.env` to match your PostgreSQL setup. `HF_TOKEN` is optional.

4. Start the application:

   ```powershell
   python app.py
   ```

   Open `http://127.0.0.1:5000` in your browser.

The first use of sentence-transformers may download its embedding model. Java analysis also requires the analyzer tools configured by the `PMD_PATH`, `SPOTBUGS_PATH`, `FINDSECBUGS_PLUGIN`, and `CHECKSTYLE_JAR` environment variables or their configured defaults.

## Knowledge base and bundled tools

The root `.gitignore` excludes `knowledge_base/`, generated uploads, and local vector-store data. Knowledge-base files are not included in a GitHub upload by default; review their source licenses and repository size before deciding whether to publish them. The indexing script expects `knowledge_base/document_manifest.csv` and the referenced source documents to be available locally.

The `tools/` directory contains third-party analysis tools. Review the licenses in that directory and the terms for any additional tools or datasets before redistributing them.

## Upload to GitHub

Create an empty repository on GitHub, then run these commands from the project directory (replace the URL with your repository's URL):

```powershell
git add .
git commit -m "Prepare CodeShield for GitHub"
git branch -M main
git remote add origin https://github.com/<USERNAME>/<REPOSITORY>.git
git push -u origin main
```

If `origin` is already configured, update it with `git remote set-url origin https://github.com/<USERNAME>/<REPOSITORY>.git` instead of adding it again.

Do not add `.env` or credentials to Git. GitHub blocks individual files larger than 100 MB; use Git LFS or keep large files out of the repository.
=======
AI-powered code quality inspection and security vulnerability detection platform using Python, Java, RAG and PostgreSQL
>>>>>>> 71fc49dffb6f014abfec8ab318eaba55c76815c6
