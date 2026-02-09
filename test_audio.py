import meeting_assistant
import config
import pc_tools
import time
import os

def test_meeting_assistant():
    print("🧪 Testing Meeting Assistant...")
    
    # 1. Initialize
    try:
        assistant = meeting_assistant.MeetingAssistant()
        print("✅ MeetingAssistant initialized.")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return

    # 2. Test Start Listening
    try:
        res = assistant.start_listening_flow()
        print(f"✅ Start Listening Result: {res}")
        if assistant.is_listening:
            print("✅ State: Listening")
        else:
            print("❌ State: Not Listening")
    except Exception as e:
        print(f"❌ Error starting listening: {e}")

    # 3. Test Stop Listening
    try:
        time.sleep(1)
        res = assistant.stop_listening_flow()
        print(f"✅ Stop Listening Result: {res}")
        if not assistant.is_listening:
            print("✅ State: Stopped")
        else:
            print("❌ State: Still Listening")
    except Exception as e:
        print(f"❌ Error stopping listening: {e}")

    # 4. Test Config
    print(f"ℹ️ N8N URL: {config.N8N_WEBHOOK_URL}")
    print(f"ℹ️ Log File: {config.MEETING_LOG_FILE}")

    # 5. Test File Append
    test_file = "test_append.txt"
    try:
        pc_tools.write_file(test_file, "Line 1\n", mode='w')
        pc_tools.write_file(test_file, "Line 2\n", mode='a')
        
        with open(test_file, 'r') as f:
            content = f.read()
            
        print(f"📄 File Content (Expect Line 1 + Line 2):\n---\n{content}---")
        
        if "Line 1" in content and "Line 2" in content:
            print("✅ Append mode works.")
        else:
            print("❌ Append mode failed.")
            
        os.remove(test_file)
    except Exception as e:
        print(f"❌ File test error: {e}")

if __name__ == "__main__":
    test_meeting_assistant()
