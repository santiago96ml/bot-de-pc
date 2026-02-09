import browser_tools
import time

def verify_live_extraction():
    print("🧪 Starting Live Verification for 'julietazamoralonginos'...")
    
    # 1. Search/Navigate to Profile
    # Using the direct URL if possible, or searching. 
    # Provided name looks like a handle, so trying direct URL first.
    profile_url = "https://www.linkedin.com/in/julietazamoralonginos/"
    print(f"   🌐 Navigating to: {profile_url}")
    
    try:
        browser_tools.go_to_url(profile_url)
        time.sleep(5) # Wait for load
        
        # 2. Extract Data
        print("   📥 Extracting Data...")
        data = browser_tools.scrape_linkedin_lead_data()
        
        # 3. Validation
        if "error" in data:
            print(f"   ❌ Extraction Failed: {data['error']}")
        else:
            print("\n✅ Extraction Successful!")
            print("------------------------------------------------")
            print(f"Name:     {data.get('name')}")
            print(f"Headline: {data.get('headline')}")
            print(f"Company:  {data.get('company')}")
            print(f"Location: {data.get('location')}")
            print(f"About:    {data.get('about')[:100]}...")
            print("------------------------------------------------")
            
    except Exception as e:
        print(f"   ❌ Script Error: {e}")

if __name__ == "__main__":
    verify_live_extraction()
