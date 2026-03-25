# AI Blog Generator (V1)

FastAPI backend that takes a keyword/topic and generates a fully formatted OGcollege-style blog as a downloadable DOCX, including a Gemini-generated image compressed under 430 KB.

## Folder structure

```
app/
  main.py
  routes.py
modules/
  title_generator.py
  competitor_analysis.py
  blog_generator.py
  image_generator.py
  image_compressor.py
  document_generator.py
utils/
  openai_client.py
  gemini_client.py
output/
  blog_output.docx
  image.jpg
```

## Setup (Windows / PowerShell)

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env` from `.env.example` and set your keys:

```bash
copy .env.example .env
notepad .env
```

Required:
- `OPENAI_API_KEY`
- `GEMINI_API_KEY`

Optional:
- `OPENAI_MODEL` (default: `gpt-4o-mini`)
- `GEMINI_IMAGE_MODEL` (default: `imagen-3.0-generate-002`)
- `OUTPUT_DIR` (default: `output`)

## Run

```bash
uvicorn app.main:app --reload
```

The API will be at `http://127.0.0.1:8000`.
The frontend UI will be at `http://127.0.0.1:8000/`.

## Use

### Web UI (recommended)

Open:

- `http://127.0.0.1:8000/`

Enter your keyword and click **Generate Blog**. Then download:
- DOCX via the UI button
- Image via the UI button

### Generate blog

Endpoint: `POST /generate-blog`

Body:

```json
{ "keyword": "COMEDK UGET 2026 Registration" }
```

Example:

```bash
# PowerShell: use curl.exe (NOT curl alias)
curl.exe -X POST "http://127.0.0.1:8000/generate-blog" -H "Content-Type: application/json" -d "{\"keyword\":\"COMEDK UGET 2026 Registration\"}"
```

Or using PowerShell-native `Invoke-RestMethod`:

```bash
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/generate-blog" -ContentType "application/json" -Body '{"keyword":"COMEDK UGET 2026 Registration"}'
```

Response:

```json
{
  "title": "Generated title ...",
  "docx_file": "output/blog_output.docx",
  "image_file": "output/image.jpg"
}
```

### Download the generated files

- `GET /download/docx`
- `GET /download/image`

## Notes

- OpenAI is used for title, competitor analysis, and full OGcollege-structured blog JSON.
- Gemini (Imagen via Generative Language API) is used for image generation.
- The service writes outputs into `output/` on each run (overwriting V1 filenames).
