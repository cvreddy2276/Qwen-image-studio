# 🎨 Qwen AI Image Studio

**A local, full-stack AI image generation application powered by Qwen 3.5 4B, Ollama, Stable Diffusion 1.5, ComfyUI, FastAPI, and React.**

Turn a simple description into an enhanced visual prompt and a generated image, all from a browser interface.

## ✨ Features

- **AI prompt enhancement:** Qwen 3.5 4B expands user descriptions into detailed image prompts.
- **Local LLM inference:** Ollama runs Qwen on your machine.
- **Text-to-image generation:** Stable Diffusion 1.5 runs through ComfyUI.
- **Automated pipeline:** FastAPI coordinates prompt enhancement, ComfyUI workflow submission, and image retrieval.
- **React interface:** Enter prompts, view generated images, and read the enhanced prompt.
- **Image gallery:** Browse images saved by the backend.
- **Image access:** Open and download generated images.

> **Current scope:** This is a predefined LLM-assisted image generation pipeline. Autonomous LLM tool selection, conversational editing, and image analysis are planned enhancements, not implemented features.

## 🏗️ Architecture

```text
User (React / Vite)
       |
       v
FastAPI  POST /generate
       |
       v
Ollama -> Qwen 3.5 4B -> Enhanced prompt
       |
       v
ComfyUI API  POST /prompt
       |
       v
Stable Diffusion 1.5 -> Saved image
       |
       v
FastAPI  /history and /images/{filename}
       |
       v
React image preview and gallery
```

Qwen produces text prompts; Stable Diffusion generates the actual image. The backend submits an API-format ComfyUI workflow and retrieves the resulting image.

## 🛠️ Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI, Uvicorn |
| Local LLM | Qwen 3.5 4B via Ollama |
| Image generation | Stable Diffusion 1.5 via ComfyUI |
| Communication | HTTP APIs, JSON |
| Image storage | Local filesystem |

## 📂 Project structure

```text
qwen-image-studio/
├── backend.py              # FastAPI endpoints
├── generate.py             # Qwen and ComfyUI orchestration
├── main.py                 # Standalone prompt-enhancement test
├── sd15_api.json           # ComfyUI API-format workflow
├── generated_images/       # Generated PNG files (local)
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   └── package.json
└── README.md
```

The virtual environment, installed AI models, and ComfyUI application are kept outside version control.

## ✅ Prerequisites

- Windows with Python, Node.js and npm installed
- Ollama installed and running
- Qwen 3.5 4B downloaded in Ollama
- ComfyUI installed and running locally
- Stable Diffusion 1.5 checkpoint available in ComfyUI
- A working SD1.5 workflow exported in **API format** as `sd15_api.json`

**Tested development hardware:** Intel Core i5-13450HX, NVIDIA RTX 3050 Laptop GPU (6 GB VRAM), 16 GB RAM. Performance and memory usage vary by model configuration. The application may need to unload Qwen before image generation to reduce GPU memory pressure.

## 🚀 Local setup (Windows PowerShell)

### 1. Clone the repository

```powershell
git clone https://github.com/YOUR_USERNAME/qwen-image-studio.git
cd qwen-image-studio
```

Replace `YOUR_USERNAME` with the actual GitHub account name.

### 2. Prepare the Python backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi uvicorn ollama requests
```

If PowerShell blocks activation, you can use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` for the current terminal session.

### 3. Set up Ollama

Install Ollama from https://ollama.com/download, then run:

```powershell
ollama pull qwen3.5:4b
ollama run qwen3.5:4b
```

Exit the interactive chat when finished testing. Ollama must remain available to the backend.

### 4. Set up ComfyUI and Stable Diffusion 1.5

1. Install ComfyUI using the official Windows instructions: https://docs.comfy.org/installation/comfyui_portable_windows
2. Place `v1-5-pruned-emaonly.safetensors` in `ComfyUI/models/checkpoints/`.
3. Start ComfyUI using its NVIDIA launcher.
4. Open http://127.0.0.1:8188.
5. Build or load an SD1.5 text-to-image workflow containing a checkpoint loader, positive and negative CLIP encoders, an empty latent image, KSampler, VAE Decode, and Save Image.
6. Export the workflow using **File → Export Workflow (API)** and save it to the repository root as `sd15_api.json`.

The checkpoint filename in the workflow must match the installed file. **Do not use a Z-Image-Turbo workflow for the SD1.5 checkpoint.**

### 5. Start the backend

From the repository root, in an activated Python environment:

```powershell
uvicorn backend:app --reload
```

Backend: http://127.0.0.1:8000  
Interactive API docs: http://127.0.0.1:8000/docs  
Health endpoint: http://127.0.0.1:8000/health

### 6. Start the frontend

In a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, typically http://localhost:5173.

**CORS:** The FastAPI application must allow the frontend origin, typically `http://localhost:5173` (and optionally `http://127.0.0.1:5173`).

## 🖼️ Usage

1. Keep Ollama, ComfyUI, FastAPI, and the Vite development server available.
2. Open the React frontend.
3. Enter a description such as: `A futuristic cyberpunk city with flying cars, neon lights, and heavy rainfall`.
4. Select **Generate Image**.
5. View the generated image and Qwen's enhanced prompt.
6. Open/download the image or browse previous images in the gallery.

The backend saves downloaded images to `generated_images/`. The current generation endpoint is synchronous, so the frontend displays a loading state while the request is processed.

## 🔌 API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Backend health response |
| POST | `/generate` | Enhance prompt and generate image |
| GET | `/images/{filename}` | Serve a saved image |
| GET | `/history` | List saved PNG images |

Example request:

```json
{
  "prompt": "A dragon flying over a medieval castle at sunset"
}
```

Example response shape:

```json
{
  "status": "success",
  "original_prompt": "A dragon flying over a medieval castle at sunset",
  "enhanced_prompt": "A detailed fantasy scene ...",
  "image_url": "/images/example.png"
}
```

The example response is illustrative; filenames and generated text will differ.

## 🧪 Troubleshooting

- **`'str' object has no attribute 'get'`:** Verify `sd15_api.json` was exported using **Export Workflow (API)** rather than ordinary workflow save.
- **Connection refused at port 8188:** Start ComfyUI and verify http://127.0.0.1:8188.
- **Connection refused at port 11434:** Verify Ollama is running and `qwen3.5:4b` is installed.
- **CORS error in browser:** Add the Vite origin to FastAPI `CORSMiddleware` and restart the backend.
- **CUDA out of memory:** Unload Qwen before ComfyUI inference, reduce image resolution, and avoid running multiple large models simultaneously.
- **Checkpoint not found:** Verify the checkpoint filename and `ComfyUI/models/checkpoints/` location, then refresh/restart ComfyUI.

## 🗺️ Roadmap

- [x] Local Qwen inference through Ollama
- [x] AI prompt enhancement
- [x] ComfyUI / Stable Diffusion text-to-image generation
- [x] Python orchestration and FastAPI integration
- [x] React image-generation interface
- [x] Image preview and local gallery
- [ ] Native LLM tool selection and tool-result feedback loop
- [ ] Conversational image refinement
- [ ] Image-to-image editing and image understanding
- [ ] Configurable generation parameters
- [ ] Persistent prompt and conversation metadata
- [ ] Background job queue and progress reporting

## 📸 Screenshots

Add screenshots of your working application here, for example:

```markdown
![Qwen AI Image Studio](screenshots/image-studio.png)
```

Create a `screenshots/` folder and commit the screenshot before enabling the Markdown image link.

## 🔒 Repository hygiene

Do not commit virtual environments, local generated images, model checkpoints, API keys, or machine-specific paths. Suggested `.gitignore` entries:

```gitignore
.venv/
venv/
__pycache__/
*.pyc
.env
.env.*
!.env.example
node_modules/
frontend/dist/
generated_images/
*.safetensors
```

The SD1.5 API workflow JSON is small and can be committed, provided it contains no private information.

## 📚 References

- [Ollama](https://ollama.com/)
- [Qwen 3.5 on Ollama](https://ollama.com/library/qwen3.5)
- [ComfyUI documentation](https://docs.comfy.org/)
- [ComfyUI workflow API format](https://docs.comfy.org/development/api-development/workflow-api-format)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Vite](https://vite.dev/)

## 👨‍💻 Project note

Built as a hands-on learning project to explore local LLM inference, prompt engineering, API orchestration, diffusion-based image generation, and full-stack integration.
