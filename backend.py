from pathlib import Path
from ollama import generate as ollama_generate
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from generate import (
    enhance_prompt,
    load_workflow,
    update_workflow,
    queue_workflow,
    wait_for_image,
    download_image,
    OUTPUT_DIR
)

app = FastAPI(
    title="Qwen AI Image Studio",
    description="AI image generation using Qwen and ComfyUI",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class GenerateRequest(BaseModel):
    prompt: str


@app.get("/health")
def health():
    return {
        "status": "running",
        "service": "Qwen AI Image Studio"
    }


@app.post("/generate")
def generate_image(request: GenerateRequest):

    try:
        enhanced_prompt = enhance_prompt(request.prompt)
        ollama_generate(
        model="qwen3.5:4b",
        prompt="",
        keep_alive=0
        )

        workflow = load_workflow()

        workflow = update_workflow(
            workflow,
            enhanced_prompt
        )

        prompt_id = queue_workflow(workflow)

        image_info = wait_for_image(prompt_id)

        image_path = download_image(image_info)

        return {
            "status": "success",
            "original_prompt": request.prompt,
            "enhanced_prompt": enhanced_prompt,
            "image_url": f"/images/{image_path.name}"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/images/{filename}")
def get_image(filename: str):

    image_path = OUTPUT_DIR / Path(filename).name

    if not image_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Image not found"
        )

    return FileResponse(image_path)


@app.get("/history")
def get_history():

    images = sorted(
        OUTPUT_DIR.glob("*.png"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    return {
        "images": [
            {
                "filename": image.name,
                "url": f"/images/{image.name}"
            }
            for image in images
        ]
    }