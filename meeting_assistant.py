import threading
import time
import speech_recognition as sr
import sounddevice as sd
import scipy.io.wavfile as wav
import numpy as np
import os
import requests
import json
import config
import llm_client
import pc_tools

class MeetingAssistant:
    def __init__(self):
        self.is_listening = False
        self.audio_thread = None
        self.recognizer = sr.Recognizer()
        # Adjust for ambient noise if needed
        self.recognizer.dynamic_energy_threshold = True
        self.fs = 44100  # Sample rate
        self.chunk_duration = 10  # Seconds per chunk
        
    def start_listening_flow(self):
        """
        Starts the background listening process.
        """
        if self.is_listening:
            return "Already listening."
        
        self.is_listening = True
        self.audio_thread = threading.Thread(target=self._listening_loop)
        self.audio_thread.daemon = True
        self.audio_thread.start()
        return "Started listening for meeting audio..."

    def stop_listening_flow(self):
        """
        Stops the background listening process.
        """
        self.is_listening = False
        return "Stopped listening."

    def _listening_loop(self):
        """
        Continuously listens to audio in chunks and processes them.
        Uses sounddevice to record to avoid PyAudio dependency.
        """
        print("🎙️ Listening loop started (using sounddevice)...")
        
        while self.is_listening:
            try:
                print("🎧 Recording chunk...")
                # Record audio
                myrecording = sd.rec(int(self.chunk_duration * self.fs), samplerate=self.fs, channels=1)
                sd.wait()  # Wait until recording is finished
                
                # Convert to int16 for WAV compatibility
                myrecording_int16 = (myrecording * 32767).astype(np.int16)
                
                # Save to specific temp file
                temp_filename = "temp_chunk.wav"
                wav.write(temp_filename, self.fs, myrecording_int16)
                
                self._process_file(temp_filename)
                
                # Cleanup
                if os.path.exists(temp_filename):
                    os.remove(temp_filename)
                        
            except Exception as e:
                print(f"❌ Error in listening loop: {e}")
                time.sleep(1)

    def _process_file(self, filename):
        """
        Transcribes and analyzes audio from file.
        """
        try:
            # Use Google Web Speech API with the file
            with sr.AudioFile(filename) as source:
                audio_data = self.recognizer.record(source)
                try:
                    text = self.recognizer.recognize_google(audio_data, language="es-ES")
                    print(f"🗣️ Heard: {text}")
                    if text:
                        # NEW: Always log the raw transcription to a file for the user to see without AI
                        raw_log = f"[AUDIO] {time.strftime('%Y-%m-%d %H:%M:%S')} - {text}\n"
                        pc_tools.write_file("raw_transcription.txt", raw_log, mode='a')
                        
                        self._analyze_transcript(text)
                except sr.UnknownValueError:
                    pass # Unintelligible
                except sr.RequestError as e:
                    print(f"Could not request results; {e}")
                    
        except Exception as e:
            print(f"Error processing audio file: {e}")

    def _analyze_transcript(self, text):
        """
        Uses LLM to classify and extract actions from the text.
        """
        # Quick heuristic to avoid sending everything to LLM
        # Stricter triggers to save tokens
        triggers = ["asigna tarea", "investiga sobre", "enviar a n8n", "crear recordatorio", "averigua", "automatización", "extraer datos", "guardar lead"]
        if not any(t in text.lower() for t in triggers):
            return

        prompt = f"""
        ANALYZE THIS AUDIO TRANSCRIPT for actionable items.
        TRANSCRIPT: "{text}"
        
        Identify if there is a:
        1. RESEARCH_TASK: User wants to know about something.
        2. ASSIGN_TASK: User assigns a task to someone.
        3. AUTOMATION_TRIGGER: User mentions automation or complex workflow.
        4. EXTRACT_LEAD: User wants to extract data from the current page/profile.
        
        Output JSON ONLY:
        {{
            "type": "RESEARCH" | "ASSIGN" | "AUTOMATION" | "EXTRACT_LEAD" | "NONE",
            "content": "extracted details",
            "assignee": "name if applicable",
            "confidence": 0-1
        }}
        """
        
        try:
            response = llm_client.get_response(prompt)
            # Clean response to ensure JSON
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
                
            data = json.loads(response.strip())
            
            if data["type"] == "RESEARCH":
                self._handle_research(data["content"])
            elif data["type"] == "ASSIGN":
                self._handle_assignment(data["content"], data.get("assignee"))
            elif data["type"] == "AUTOMATION":
                self._handle_automation(data)
            elif data["type"] == "EXTRACT_LEAD":
                self._handle_lead_extraction()
                
        except Exception as e:
            print(f"Error analyzing intent: {e}")

    def _handle_research(self, topic):
        """
        Triggers a research request (mock or real).
        """
        print(f"🔍 Research Triggered: {topic}")
        # In a real loop, we might inject this back into NeuronalCore's queue
        # For now, we just log it as a TODO or append to file
        log_entry = f"[RESEARCH] {time.strftime('%Y-%m-%d %H:%M:%S')} - {topic}\n"
        pc_tools.write_file(config.MEETING_LOG_FILE, log_entry, mode='a')

    def _handle_assignment(self, task, assignee):
        """
        Saves task assignment.
        """
        print(f"📝 Task Assigned: {task} -> {assignee}")
        log_entry = f"[TASK] {time.strftime('%Y-%m-%d %H:%M:%S')} - {assignee}: {task}\n"
        pc_tools.write_file(config.MEETING_LOG_FILE, log_entry, mode='a')

    def _handle_automation(self, data):
        """
        Sends payload to n8n.
        """
        if not config.N8N_WEBHOOK_URL:
            # Try to read local env file again if possible or just warn
            print("⚠️ n8n Webhook not configured.")
            return

        print(f"⚡ Triggering n8n: {data}")
        try:
            requests.post(config.N8N_WEBHOOK_URL, json=data)
        except Exception as e:
            print(f"Error sending to n8n: {e}")

    def _handle_lead_extraction(self):
        """
        Triggers lead extraction via NeuronalCore.
        """
        print("👤 Lead Extraction Triggered via Voice")
        import neuronal_core
        core = neuronal_core.NeuronalCore()
        # Create a synthetic request to trigger the EXTRACT_LEAD_DATA tool
        # This will be picked up by think_and_act generator
        for update in core.think_and_act("EXTRACT_LEAD_DATA"):
             # We just log the progress to meeting tasks
             if "Lead Data Extracted Successfully" in update:
                  pc_tools.write_file(config.MEETING_LOG_FILE, f"[LEAD] {time.strftime('%Y-%m-%d %H:%M:%S')} - Data extracted.\n", mode='a')
