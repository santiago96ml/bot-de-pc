from config import LI_AT_COOKIE

def main():
    if LI_AT_COOKIE:
        print(f"Successfully loaded LI_AT_COOKIE: {LI_AT_COOKIE[:10]}...{LI_AT_COOKIE[-10:]}")
        print("Ready to connect to LinkedIn.")
    else:
        print("Failed to load LI_AT_COOKIE.")

if __name__ == "__main__":
    main()
