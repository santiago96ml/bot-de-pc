from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import urllib.parse
import config
import human_behavior
import random

# Global variable for Singleton Driver
_global_driver = None
_current_profile = None

def get_driver(profile_name="personal"):
    """
    Returns the existing Chrome WebDriver instance or creates a new one.
    Handles profile switching by restarting the driver if the requested profile differs.
    """
    global _global_driver, _current_profile
    
    # Check if we need to switch profiles
    if _global_driver and _current_profile != profile_name:
        try:
            print(f"🔄 Switching profile from {_current_profile} to {profile_name}...")
            _global_driver.quit()
        except:
            pass
        _global_driver = None

    # Check if driver is already initialized and alive
    if _global_driver:
        try:
            _global_driver.current_url
            return _global_driver
        except:
            _global_driver = None

    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define profile directory based on name
    if profile_name == "company":
        profile_dir = os.path.join(current_dir, "chrome_profile_company")
    else:
        profile_dir = os.path.join(current_dir, "chrome_profile_personal")

    # Update current profile tracker
    _current_profile = profile_name
    
    chrome_options = Options()
    chrome_options.add_experimental_option("detach", True)
    
    # Persistent Profile Argument
    chrome_options.add_argument(f"user-data-dir={profile_dir}")
    
    # Add anti-bot arguments
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # SILENT MEETING: Disable camera and mic permissions by default
    prefs = {
        "profile.default_content_setting_values.media_stream_mic": 2, # 1:allow, 2:block
        "profile.default_content_setting_values.media_stream_camera": 2,
        "profile.default_content_setting_values.notifications": 2
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    service = Service(ChromeDriverManager().install())
    
    try:
        _global_driver = webdriver.Chrome(service=service, options=chrome_options)
    except Exception as e:
        if "Chrome instance exited" in str(e) or "DevToolsActivePort file doesn't exist" in str(e):
            raise Exception(f"❌ ERROR: Perfil '{profile_name}' bloqueado. Cierra otras ventanas de Chrome.")
        raise e
    
    # Stealth adjustments
    _global_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return _global_driver

def login_with_cookie(driver, cookie_value):
    """
    Attempts to log in using the provided cookie value.
    Clears existing cookies first to ensure clean switch.
    """
    if not cookie_value:
        return "No cookie provided."

    # Go to domain root first
    if "linkedin.com" not in driver.current_url:
        driver.get("https://www.linkedin.com")
        human_behavior.random_sleep(2, 4)
    
    # Clear existing cookies to avoid conflicts
    driver.delete_all_cookies()
    
    driver.add_cookie({
        'name': 'li_at',
        'value': cookie_value,
        'domain': '.linkedin.com'
    })
    driver.refresh()
    human_behavior.random_sleep(3, 5)
    return "Login attempt with new cookie completed."

def search_profile(name):
    """
    Opens LinkedIn and searches for the given name.
    """
    try:
        driver = get_driver()
        
        # Simulate human mouse move before starting
        human_behavior.move_mouse_to_center_of_screen()
        
        # 1. Login if needed
        # We don't want to force login if we are already there searching
        # but for specific profile search we assume starting fresh or from search
        
        # 2. Construct Search URL
        encoded_name = urllib.parse.quote(name)
        search_url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_name}"
        
        # 3. Navigate
        go_to_url(search_url)
        
        return f"He abierto LinkedIn y buscado a '{name}'."
    except Exception as e:
        return f"Error al intentar automatizar LinkedIn: {str(e)}"

def go_to_url(url):
    """
    Navigates the browser to a specific URL using human-like behavior.
    """
    try:
        driver = get_driver()
        
        # Simulate mouse move to address bar (approximate top left)
        # human_behavior.simulate_mouse_move_to(200, 50) 
        
        driver.get(url)
        
        # Simulate reading the new page title
        human_behavior.random_sleep(2, 5)
        
        return f"Navegando a: {url}"
    except Exception as e:
        return f"Error navegando a {url}: {str(e)}"

def scrape_page_content():
    """
    Returns the text content of the current page after scrolling like a human.
    """
    try:
        driver = get_driver()
        
        # Scroll to read content
        human_behavior.human_scroll(driver)
        
        body_text = driver.find_element("tag name", "body").text
        # Limit content
        return body_text[:4000]
    except Exception as e:
        return f"Error leyendo la página: {str(e)}"

def check_login_status():
    """
    Checks if the current page requires login.
    """
    try:
        driver = get_driver()
        current_url = driver.current_url.lower()
        if "login" in current_url or "signin" in current_url or "auth" in current_url:
            return True, current_url
        return False, current_url
    except:
        return False, "unknown"

def automate_google_meet_join(driver):
    """
    Automates the process of entering a Google Meet.
    Attempts to:
    1. Dismiss any permission/initial popups.
    2. Turn off microphone and camera manually via UI if they are on.
    3. Enter "bot" as the name if prompted.
    4. Click "Join now" or "Ask to join".
    """
    print("🤖 Automating Google Meet Join...")
    time.sleep(5) # Wait for page to load initial elements
    
    # 1. Look for Name Input if it exists (usually when not logged in or in certain modes)
    try:
        name_input = driver.find_elements("css selector", "input[type='text']")
        for inp in name_input:
            if inp.is_displayed():
                inp.clear()
                inp.send_keys("bot")
                print("✅ Entered name: bot")
                time.sleep(1)
                break
    except:
        pass

    # 2. Turn off Camera and Mic if buttons are present and look "active"
    # Note: We already set prefs to block, but clicking them ensures UI state and avoids "access requested" overlays
    try:
        # Looking for buttons with aria-label containing "mic" or "cam" (common in Meet)
        buttons = driver.find_elements("tag name", "button")
        for btn in buttons:
            label = str(btn.get_attribute("aria-label")).lower()
            if "mic" in label or "micrófono" in label:
                 # Check if it's already off or if we should click it
                 # In Spanish: "Desactivar micrófono" (means it's ON)
                 if "desactivar" in label or "turn off" in label:
                     btn.click()
                     print("✅ Turned off Mic via UI")
            
            if "camera" in label or "cámara" in label:
                 if "desactivar" in label or "turn off" in label:
                     btn.click()
                     print("✅ Turned off Camera via UI")
    except Exception as e:
        print(f"⚠️ Warning during mic/cam toggle: {e}")

    # 3. Click Join / Ask to Join
    join_keywords = ["unirme ahora", "unirse ahora", "join now", "pedir unirse", "ask to join"]
    try:
        buttons = driver.find_elements("tag name", "button")
        for btn in buttons:
            text = btn.text.lower()
            if any(kw in text for kw in join_keywords):
                btn.click()
                print(f"✅ Clicked join button: {text}")
                return f"Meeting Join clicked: {text}"
    except Exception as e:
        print(f"❌ Error clicking join: {e}")
        
    return "Automation steps completed (Join button might not have been found or already joined)"

def automate_zoom_join(driver):
    """
    Automates the process of entering a Zoom meeting via the web client.
    Attempts to:
    1. Click 'Join from your browser' if the app prompt appears.
    2. Enter 'bot' as the name.
    3. Join and handle audio popups.
    4. Toggle camera and microphone off via UI.
    """
    print("🤖 Automating Zoom Join...")
    time.sleep(5)
    
    # 1. Look for 'Join from your browser' link
    # This often appears after the browser tries to open the Zoom app
    try:
        links = driver.find_elements("tag name", "a")
        for link in links:
            if "join from your browser" in link.text.lower() or "unirse mediante el navegador" in link.text.lower():
                link.click()
                print("✅ Clicked 'Join from your browser'")
                time.sleep(5)
                break
    except:
        pass

    # 2. Handle Name Input
    try:
        # Zoom often uses input with ID 'input-name' or just text input
        name_input = driver.find_elements("css selector", "input[id='input-name'], input[type='text']")
        for inp in name_input:
            if inp.is_displayed():
                inp.clear()
                inp.send_keys("bot")
                print("✅ Entered name: bot")
                time.sleep(1)
                break
        
        # Click the subsequent 'Join' button
        buttons = driver.find_elements("tag name", "button")
        for btn in buttons:
            if "unirse" in btn.text.lower() or "join" in btn.text.lower():
                btn.click()
                print("✅ Clicked Join Button after name")
                time.sleep(5)
                break
    except Exception as e:
        print(f"⚠️ Warning during Zoom name/join: {e}")

    # 3. Handle 'Join Audio by Computer' popup
    try:
        buttons = driver.find_elements("tag name", "button")
        for btn in buttons:
            if "computer audio" in btn.text.lower() or "audio por computadora" in btn.text.lower():
                btn.click()
                print("✅ Clicked Join Audio by Computer")
                time.sleep(2)
                break
    except:
        pass

    # 4. Toggle Camera and Mic Off via UI buttons
    try:
        buttons = driver.find_elements("tag name", "button")
        for btn in buttons:
            label = str(btn.get_attribute("aria-label")).lower()
            if "mute" in label or "silenciar" in label or "mic" in label:
                if "unmute" not in label and "activar" not in label: # If it doesn't say "unmute", it might be on
                    btn.click()
                    print("✅ Muted Mic via UI")
            
            if "video" in label or "cam" in label:
                if "start" not in label and "iniciar" not in label: # If it doesn't say "start", it might be on
                    btn.click()
                    print("✅ Stopped Camera via UI")
    except Exception as e:
        print(f"⚠️ Warning during Zoom mic/cam toggle: {e}")

    return "Zoom automation steps completed"

def scrape_linkedin_lead_data():
    """
    Extracts structured lead data from the current LinkedIn profile page.
    """
    try:
        driver = get_driver()
        
        # Scroll to ensure elements are loaded
        human_behavior.human_scroll(driver)
        
        data = {
            "name": "Unknown",
            "headline": "Unknown",
            "company": "Unknown",
            "location": "Unknown",
            "profile_url": driver.current_url,
            "about": "Unknown"
        }
        
        # 1. Name and Headline (usually in the top card)
        try:
            name_element = driver.find_element("css selector", "h1.text-heading-xlarge")
            data["name"] = name_element.text.strip()
            
            headline_element = driver.find_element("css selector", "div.text-body-medium.break-words")
            data["headline"] = headline_element.text.strip()
        except:
            pass
            
        # 2. Location
        try:
            location_element = driver.find_element("css selector", "span.text-body-small.inline.t-black--light.break-words")
            data["location"] = location_element.text.strip()
        except:
            pass
            
        # 3. Company (current)
        try:
            # Look for experience section or the top card company indicator
            company_element = driver.find_element("css selector", "button[aria-label^='Current company']")
            data["company"] = company_element.text.strip()
        except:
            try:
                # Fallback to general experience selector
                company_elements = driver.find_elements("css selector", "span.t-14.t-normal")
                for el in company_elements:
                    if " · " in el.text: # Often indicates company + duration
                        data["company"] = el.text.split(" · ")[0].strip()
                        break
            except:
                pass

        # 4. About Section
        try:
            about_section = driver.find_element("id", "about").find_element("xpath", "..")
            about_text = about_section.text.replace("About\n", "").strip()
            # Limit about text
            data["about"] = about_text[:500] + ("..." if len(about_text) > 500 else "")
        except:
            pass
            
        return data
    except Exception as e:
        return {"error": f"Error scraping lead data: {str(e)}"}

def load_cookies(domain, cookie_value):
    """
    Loads a raw cookie string into the browser for the current domain.
    """
    try:
        driver = get_driver()
        # Assume user provided the valid domain cookie
        cookie = {'name': 'li_at', 'value': cookie_value, 'domain': f'.{domain}'}
        
        driver.add_cookie(cookie)
        driver.refresh()
        human_behavior.random_sleep(2, 4)
        
        return f"Cookie cargada para {domain}"
    except Exception as e:
        return f"Error cargando cookie: {str(e)}"
