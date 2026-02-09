from neuronal_core import NeuronalCore
from unittest import mock
import json

def test_fast_track():
    core = NeuronalCore()
    
    print("Testing FAST-TRACK logic (Expanded)...")
    
    # 1. Test Meet URL
    res_meet = core._fast_track_analysis("Entra a esta reunión: https://meet.google.com/abc-defg-hij")
    print(f"Meet Result: {res_meet}")
    assert "JOIN_MEETING" in res_meet
    
    # 2. Test Zoom URL
    res_zoom = core._fast_track_analysis("Join zoom: https://zoom.us/j/123456789")
    print(f"Zoom Result: {res_zoom}")
    assert "JOIN_MEETING" in res_zoom
    
    # 3. Test Google Doc
    res_doc = core._fast_track_analysis("Check this doc: https://docs.google.com/document/d/123")
    print(f"Doc Result: {res_doc}")
    assert "BROWSER_GO_TO" in res_doc
    
    # 4. Test Google Sheets
    res_sheets = core._fast_track_analysis("Abre mi hoja de calculo de gastos")
    print(f"Sheets Result: {res_sheets}")
    assert "GOOGLE_OPEN_SHEET" == res_sheets

    # 5. Test Research (Direct Gemini)
    res_research = core._fast_track_analysis("Investiga los beneficios de la cúrcuma")
    print(f"Research Result: {res_research}")
    assert "GOOGLE_ASK_GEMINI" in res_research

    # 6. Test Gemini Keyword
    res_gemini = core._fast_track_analysis("abrir gemini y preguntar sobre el clima")
    print(f"Gemini Keyword Result: {res_gemini}")
    assert "GOOGLE_ASK_GEMINI" in res_gemini

    # 7. Test LinkedIn Search
    res_li = core._fast_track_analysis("buscar en linkedin a Juan Perez")
    print(f"LinkedIn Result: {res_li}")
    assert "SEARCH_LINKEDIN" in res_li
    
    # 8. Test Normal Request (No Fast Track)
    res_normal = core._fast_track_analysis("Hola bot, ¿cómo estás?")
    print(f"Normal Result: {res_normal}")
    assert res_normal is None
    
    print("✅ All Expanded Fast-Track tests passed!")

if __name__ == "__main__":
    test_fast_track()
