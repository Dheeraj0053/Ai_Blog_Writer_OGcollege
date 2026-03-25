import os
from typing import Any, Dict

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from modules.title_generator import generate_title
from modules.competitor_analysis import analyze_competitors
from modules.blog_generator import generate_blog
from modules.image_generator import generate_image_bytes
from modules.image_compressor import compress_image_to_jpeg_under_size
from modules.document_generator import build_docx


router = APIRouter()


class GenerateBlogRequest(BaseModel):
    keyword: str = Field(..., min_length=3, max_length=200)


@router.get("/")
def root() -> FileResponse:
    return FileResponse("frontend/index.html", media_type="text/html")


@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@router.get("/api", response_class=HTMLResponse)
def api_home() -> str:
    return (
        "<h3>AI Blog Generator API</h3>"
        "<p>Status: ok</p>"
        "<p>Use <code>POST /generate-blog</code> to generate content.</p>"
        "<p>Swagger docs: <a href='/docs'>/docs</a></p>"
    )


@router.post("/generate-blog")
def generate_blog_endpoint(payload: GenerateBlogRequest) -> Dict[str, Any]:
    try:
        output_dir = os.getenv("OUTPUT_DIR", "output")
        os.makedirs(output_dir, exist_ok=True)

        title = generate_title(payload.keyword)
        competitor = analyze_competitors(payload.keyword)
        blog = generate_blog(keyword=payload.keyword, title=title, competitor_analysis=competitor)

        image_prompt = blog["gemini_image_prompt"]
        raw_image_bytes, mime = generate_image_bytes(image_prompt=image_prompt, width=1200, height=565)

        image_path = os.path.join(output_dir, "image.jpg")
        compress_image_to_jpeg_under_size(
            image_bytes=raw_image_bytes,
            input_mime=mime,
            output_path=image_path,
            max_bytes=430 * 1024,
            target_size=(1200, 565),
        )

        docx_path = os.path.join(output_dir, "blog_output.docx")
        build_docx(blog=blog, image_path=image_path, output_path=docx_path)

        return {
            "title": title,
            "docx_file": docx_path.replace("\\", "/"),
            "image_file": image_path.replace("\\", "/"),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate blog: {e}")


@router.get("/download/docx")
def download_docx() -> FileResponse:
    output_dir = os.getenv("OUTPUT_DIR", "output")
    path = os.path.join(output_dir, "blog_output.docx")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="DOCX not found. Generate a blog first.")
    return FileResponse(path, filename="blog_output.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


@router.get("/download/image")
def download_image() -> FileResponse:
    output_dir = os.getenv("OUTPUT_DIR", "output")
    path = os.path.join(output_dir, "image.jpg")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Image not found. Generate a blog first.")
    return FileResponse(path, filename="image.jpg", media_type="image/jpeg")

