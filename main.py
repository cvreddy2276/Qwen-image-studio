from ollama import chat

MODEL = "qwen3.5:4b"


def enhance_prompt(user_prompt):

    response = chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert AI image prompt engineer. "
                    "Convert user requests into detailed prompts "
                    "suitable for Stable Diffusion. "
                    "Include subject, environment, lighting, "
                    "composition, and visual style. "
                    "Preserve the user's original intent. "
                    "Return only the enhanced prompt."
                )
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.message.content


if __name__ == "__main__":

    user_prompt = input("Describe your image: ")

    enhanced_prompt = enhance_prompt(user_prompt)

    print("\nEnhanced Image Prompt:\n")
    print(enhanced_prompt)