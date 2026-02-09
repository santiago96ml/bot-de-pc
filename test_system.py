import time
import neuronal_core
import browser_tools
import pc_tools
import os

def run_tests():
    print("🧪 INICIANDO TESTEO PROFUNDO DEL SISTEMA...")
    core = neuronal_core.NeuronalCore()
    
    # Test 1: PC Tools (Safe, no browser)
    print("\n[1/5] Probando Herramientas de PC...")
    try:
        # Create a dummy file
        test_file = "test_log.txt"
        res = core._execute_tool("PC_WRITE_FILE", f"{test_file}|Test content")
        print(f"   ✅ PC_WRITE_FILE: {res}")
        
        # Open Notepad (Visual check for user)
        # res = core._execute_tool("PC_OPEN_APP", "notepad")
        # print(f"   ✅ PC_OPEN_APP: {res}")
    except Exception as e:
        print(f"   ❌ ERROR PC Tools: {e}")

    # Test 2: Personal Profile & Google
    print("\n[2/5] Probando Perfil PERSONAL + Google Workspace...")
    try:
        # Force profile switch
        print("   🔄 Iniciando Perfil Personal...")
        browser_tools.get_driver(profile_name="personal")
        time.sleep(2)
        
        print("   🌐 Go to Google Sheets...")
        res = core._execute_tool("GOOGLE_OPEN_SHEET", "")
        print(f"   ✅ Result: {res}")
        time.sleep(3)
        
        print("   🌐 Go to Google Docs...")
        res = core._execute_tool("GOOGLE_CREATE_DOC", "")
        print(f"   ✅ Result: {res}")
        time.sleep(3)
        
    except Exception as e:
        print(f"   ❌ ERROR Personal Profile: {e}")

    # Test 3: Airtable (Personal)
    print("\n[3/5] Probando Airtable (Personal)...")
    try:
        res = core._execute_tool("AIRTABLE_GO_TO", "")
        print(f"   ✅ Result: {res}")
        time.sleep(3)
    except Exception as e:
        print(f"   ❌ ERROR Airtable: {e}")

    # Test 4: LinkedIn (Personal)
    print("\n[4/5] Probando LinkedIn (Personal)...")
    try:
        res = core._execute_tool("SEARCH_LINKEDIN", "Elon Musk")
        print(f"   ✅ Result: {res}")
        time.sleep(5)
    except Exception as e:
        print(f"   ❌ ERROR LinkedIn: {e}")

    # Test 5: Profile Switching (Company)
    print("\n[5/5] Probando Cambio a Perfil EMPRESA...")
    try:
        print("   🔄 Cambiando a Perfil Empresa (Browser debe reiniciarse)...")
        browser_tools.get_driver(profile_name="company")
        time.sleep(5)
        
        print("   🌐 Verificando Google (Empresa)...")
        res = core._execute_tool("BROWSER_GO_TO", "https://gmail.com")
        print(f"   ✅ Result: {res}")
        time.sleep(3)
        
    except Exception as e:
        print(f"   ❌ ERROR Company Profile: {e}")

    print("\n🏁 TESTEO FINALIZADO. Revisa la consola y las ventanas abiertas.")

if __name__ == "__main__":
    run_tests()
