from openai import OpenAI
import time
import config

def get_response(prompt):
    if not config.OPENROUTER_API_KEY:
        return "Error: OPENROUTER_API_KEY not found in environment variables."

    client = OpenAI(
        base_url=config.OPENROUTER_BASE_URL,
        api_key=config.OPENROUTER_API_KEY,
    )

    try:
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "https://linkedin-bot.com",
                "X-Title": "LinkedIn Neuronal Bot",
            },
            model=config.OPENROUTER_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error details: {str(e)}"
