from config import LI_AT_COOKIE
import llm_client

def main():
    if LI_AT_COOKIE:
        print(f"Successfully loaded LI_AT_COOKIE: {LI_AT_COOKIE[:10]}...{LI_AT_COOKIE[-10:]}")
        print("Ready to connect to LinkedIn.")
    else:
        print("Failed to load LI_AT_COOKIE.")

    print("\n--- Testing OpenRouter Integration ---")
    response = llm_client.get_response("Hola, ¿quién eres?")
    print(f"LLM Response: {response}")

if __name__ == "__main__":
    main()
