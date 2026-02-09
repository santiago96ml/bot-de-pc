import browser_tools
import time

def debug_extraction():
    print("🐛 Debugging Extraction...")
    profile_url = "https://www.linkedin.com/in/julietazamoralonginos/"
    browser_tools.go_to_url(profile_url)
    time.sleep(5)
    
    driver = browser_tools.get_driver()
    
    # Dump a portion of the HTML to see what's going on
    html_sample = driver.page_source[:5000] 
    print(f"HTML Sample:\n{html_sample}")
    
    # Check if we are logged in or blocked
    if "authwall" in driver.current_url or "login" in driver.current_url:
        print("⚠️ BLOCKED: Redirected to login/authwall.")
    
    # Try generic tag search to see what's available
    h1s = driver.find_elements("tag name", "h1")
    print(f"Found {len(h1s)} H1 elements:")
    for h in h1s:
        print(f" - {h.text} (Class: {h.get_attribute('class')})")

if __name__ == "__main__":
    debug_extraction()
