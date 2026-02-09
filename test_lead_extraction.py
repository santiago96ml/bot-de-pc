import browser_tools
from unittest import mock

def test_lead_extraction():
    print("🧪 Testing Lead Extraction Logic...")
    
    # Mock driver and elements
    mock_driver = mock.MagicMock()
    mock_driver.current_url = "https://www.linkedin.com/in/test-profile/"
    
    # Define mock elements for scraping
    mock_name = mock.MagicMock(text="Juan Perez")
    mock_headline = mock.MagicMock(text="Software Engineer at TechCorp")
    mock_location = mock.MagicMock(text="Madrid, Spain")
    mock_company = mock.MagicMock(text="TechCorp")
    mock_about = mock.MagicMock(text="About\nExperienced developer specialized in Python.")
    
    def side_effect(by, value):
        if "h1.text-heading-xlarge" in value: return mock_name
        if "div.text-body-medium" in value: return mock_headline
        if "span.text-body-small" in value: return mock_location
        if "aria-label^='Current company'" in value: return mock_company
        if value == "about": return mock_about
        raise Exception(f"Element {value} not found")

    mock_driver.find_element.side_effect = side_effect
    
    with mock.patch('browser_tools.get_driver', return_value=mock_driver):
        with mock.patch('human_behavior.human_scroll'):
            data = browser_tools.scrape_linkedin_lead_data()
            
    print(f"Extracted Data: {data}")
    
    assert data["name"] == "Juan Perez"
    assert "TechCorp" in data["company"]
    assert "Madrid" in data["location"]
    
    print("✅ Lead Extraction Logic Test Passed!")

if __name__ == "__main__":
    test_lead_extraction()
