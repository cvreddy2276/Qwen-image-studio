from ollama import generate
import json
import time
import random
from pathlib import Path

import requests
from ollama import chat


# Configuration
OLLAMA_MODEL = "qwen3.5:4b"
COMFY_URL = "http://127.0.0.1:8188"

BASE_DIR = Path(__file__).resolve().parent
WORKFLOW_FILE = BASE_DIR / "sd15_api.json"
OUTPUT_DIR = BASE_DIR / "generated_images"

OUTPUT_DIR.mkdir(exist_ok=True)


# Step 1: Generate an enhanced image prompt
def enhance_prompt(user_prompt):

    print("\nEnhancing prompt with Qwen...")

    response = chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert Stable Diffusion "
                    "image prompt engineer. "
                    "Rewrite the user's description into "
                    "a detailed visual prompt. "
                    "Include subject, lighting, environment, "
                    "composition, and artistic style. "
                    "Preserve the user's intent. "
                    "Return only the enhanced prompt."
                )
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.message.content.strip()


# Step 2: Load the ComfyUI workflow
def load_workflow():

    if not WORKFLOW_FILE.exists():
        raise FileNotFoundError(
            f"Workflow not found: {WORKFLOW_FILE}"
        )

    with open(WORKFLOW_FILE, "r", encoding="utf-8") as file:
        workflow = json.load(file)

    # Handle an API workflow wrapped in a prompt field
    if isinstance(workflow, dict) and "prompt" in workflow:
        workflow = workflow["prompt"]

    if not isinstance(workflow, dict):
        raise ValueError(
            "Workflow must be a JSON object."
        )

    for node_id, node in workflow.items():

        if not isinstance(node, dict):
            raise ValueError(
                f"Invalid node {node_id}: expected a dictionary, "
                f"got {type(node).__name__}. "
                "Export the workflow using "
                "File > Export Workflow (API)."
            )

        if "class_type" not in node:
            raise ValueError(
                f"Node {node_id} has no class_type. "
                "Check that you exported the API workflow."
            )

    return workflow


# Step 3: Update the workflow
def update_workflow(workflow, enhanced_prompt):

    positive_nodes = []
    sampler_nodes = []

    for node_id, node in workflow.items():

        node_type = node.get("class_type")

        if node_type == "CLIPTextEncode":
            positive_nodes.append(node_id)

        elif node_type == "KSampler":
            sampler_nodes.append(node_id)

    if len(positive_nodes) != 2:
        raise ValueError(
            "Expected exactly two CLIPTextEncode nodes."
        )

    if len(sampler_nodes) != 1:
        raise ValueError(
            "Expected exactly one KSampler node."
        )

    sampler = workflow[sampler_nodes[0]]
    positive_id = str(sampler["inputs"]["positive"][0])

    if positive_id not in positive_nodes:
        raise ValueError(
            "Could not identify the positive prompt node."
        )

    workflow[positive_id]["inputs"]["text"] = enhanced_prompt

    # Generate a different image each run
    sampler["inputs"]["seed"] = random.randint(
        0, 2**32 - 1
    )

    return workflow


# Step 4: Submit workflow to ComfyUI
def queue_workflow(workflow):

    print("\nSending workflow to ComfyUI...")

    response = requests.post(
        f"{COMFY_URL}/prompt",
        json={"prompt": workflow},
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if "prompt_id" not in result:
        raise RuntimeError(
            f"ComfyUI rejected the workflow: {result}"
        )

    return result["prompt_id"]


# Step 5: Check generation status
def wait_for_image(prompt_id):

    print("\nGenerating image...")

    deadline = time.monotonic() + 600

    while time.monotonic() < deadline:

        response = requests.get(
            f"{COMFY_URL}/history/{prompt_id}",
            timeout=30
        )

        response.raise_for_status()

        history = response.json()

        if prompt_id in history:

            result = history[prompt_id]

            status = result.get("status", {})

            if status.get("status_str") == "error":
                raise RuntimeError(
                    f"ComfyUI generation failed: {status}"
                )

            outputs = result.get("outputs", {})

            for node_output in outputs.values():

                images = node_output.get("images", [])

                if images:
                    return images[0]

            if status.get("completed"):
                raise RuntimeError(
                    "Generation completed without a saved image."
                )

        time.sleep(2)

    raise TimeoutError(
        "Image generation exceeded the configured timeout."
    )


# Step 6: Download generated image
def download_image(image_info):

    params = {
        "filename": image_info["filename"],
        "subfolder": image_info.get("subfolder", ""),
        "type": image_info.get("type", "output")
    }

    response = requests.get(
        f"{COMFY_URL}/view",
        params=params,
        timeout=60
    )

    response.raise_for_status()

    filename = Path(image_info["filename"]).name

    output_path = OUTPUT_DIR / filename

    output_path.write_bytes(response.content)

    return output_path


# Main program
def main():

    user_prompt = input(
        "\nDescribe the image you want: "
    ).strip()

    if not user_prompt:
        print("Please enter an image description.")
        return

    enhanced_prompt = enhance_prompt(user_prompt)
    generate(
    model=OLLAMA_MODEL,
    prompt="",
    keep_alive=0
)

    print("\nEnhanced prompt:")
    print(enhanced_prompt)

    workflow = load_workflow()

    workflow = update_workflow(
        workflow,
        enhanced_prompt
    )

    prompt_id = queue_workflow(workflow)

    print(f"\nComfyUI prompt ID: {prompt_id}")

    image_info = wait_for_image(prompt_id)

    image_path = download_image(image_info)

    print("\nImage generated successfully!")
    print(f"Saved to: {image_path}")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print(f"\nError: {error}")
