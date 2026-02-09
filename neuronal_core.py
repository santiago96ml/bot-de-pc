import llm_client
import browser_tools
import pc_tools
import json
import time
import pc_tools
import json
import time
import urllib.parse
import config
import meeting_assistant

class ContextGatherer:
    def __init__(self):
        pass

    def needs_clarification(self, user_request, history):
        """
        Determines if the user request needs more context.
        Returns: (needs_clarification (bool), response_or_question (str))
        """
        # Simple heuristic: If it's a short request and we haven't asked anything yet, ask.
        # Ideally this uses a fast LLM call.
        prompt = f"""
        User Request: "{user_request}"
        Conversation History: {history}
        
        You are an expert analyst. Does this request need more context to be executed effectively?
        If YES, output: CLARIFY: <Specific question to ask the user>
        If NO (it's clear enough to start), output: EXECUTE: <Summary of goal>
        """
        response = llm_client.get_response(prompt)
        
        if "CLARIFY:" in response:
            return True, response.split("CLARIFY:")[1].strip()
        elif "EXECUTE:" in response:
            return False, response.split("EXECUTE:")[1].strip()
        else:
            # Fallback
            return False, response

class NeuronalCore:
    def __init__(self):
        self.history = []
        self.context_gatherer = ContextGatherer()
        self.meeting_assistant = meeting_assistant.MeetingAssistant()
        self.tools_description = """
        AVAILABLE TOOLS:
        1. BROWSER_GO_TO: <url> (Navigates to a URL)
        2. BROWSER_SCRAPE: (Returns text content of current page)
        3. SEARCH_LINKEDIN: <name> (Specific for LinkedIn profiles)
        4. PC_OPEN_APP: <app_name> (Opens an application like 'notepad', 'calc', 'winword')
        5. PC_WRITE_FILE: <path>|<content> (Writes content to a file)
        6. FINAL_ANSWER: <text> (When the task is done)
        """

    def think_and_act(self, user_request, active_profile="personal", max_steps=1000):
        """
        Main loop: Plan -> Act -> Observe -> Repeat
        YIELDS the current execution log for real-time updates.
        """
        # Set the active profile for this session
        self.active_profile = active_profile
        
        # Ensure browser is ready with correct profile
        try:
             browser_tools.get_driver(profile_name=active_profile)
        except Exception as e:
             yield f"❌ Error iniciando perfil {active_profile}: {str(e)}"
             return

        start_time = time.time()
        execution_log = []
        recent_actions = []
        
        # Enhanced Tools Description
        tools_desc = """
        AVAILABLE TOOLS:
        1. BROWSER_GO_TO: <url>
        2. BROWSER_SCRAPE: (Get page text)
        3. SEARCH_LINKEDIN: <name>
        4. GOOGLE_OPEN_SHEET: (Opens Google Sheets)
        5. GOOGLE_CREATE_DOC: (Creates new Google Doc)
        6. GOOGLE_ASK_GEMINI: <prompt> (Asks Google Gemini)
        7. AIRTABLE_GO_TO: (Opens Airtable)
        8. PC_OPEN_APP: <app_name>
        9. PC_WRITE_FILE: <path>|<content>
        10. JOIN_MEETING: <url> (Joins meeting and starts listening)
        11. START_LISTENING: (Starts listening for tasks/research)
        12. STOP_LISTENING: (Stops listening)
        13. EXTRACT_LEAD_DATA: (Extracts name, company, role from current LinkedIn profile)
        14. FINAL_ANSWER: <text>
        """

        # 1. Initial Planning (The "Council") - Update with refined goal
        plan_prompt = f"""
        GOAL: {user_request}
        CONTEXT: 
        - IDENTITY: {active_profile.upper()}
        - USER NAME: {config.MY_NAME}
        - USER ROLE: {config.MY_ROLE}
        - PREFERRED LANGUAGE: {config.PREFERRED_LANGUAGE}
        - DEFAULT DOC TITLE: {config.DEFAULT_DOC_TITLE}
        
        {tools_desc}
        
        You are the 'Neuronal Core'. Think step-by-step.
        Determine the sequence of actions needed to achieve the GOAL.
        Output ONLY the first tool command to execute.
        If no tool is needed, output FINAL_ANSWER: <your response>.
        """
        
        current_step = 0
        while current_step < max_steps:
            # Smart Timeout Check (700s)
            elapsed_time = time.time() - start_time
            if elapsed_time > 700:
                msg = f"⏱️ TIEMPO: Han pasado {int(elapsed_time)} segundos. Pausando por seguridad."
                execution_log.append(msg)
                yield "\n".join(execution_log) + f"\n⏳ TIEMPO EXCEDIDO: ¿Continuar?"
                return

            # Check for login status before acting (if browser is open)
            try:
                login_needed, url = browser_tools.check_login_status()
                if login_needed:
                    msg = f"🛑 DETENIDO: Se requiere inicio de sesión en {url}."
                    execution_log.append(msg)
                    yield "\n".join(execution_log) + f"\n🔑 Por favor, loguéate y di 'continuar'."
                    return
            except:
                pass

            # FAST TRACK: Check if we can skip planning for obvious URLs or Research
            if current_step == 0:
                fast_response = self._fast_track_analysis(user_request)
                if fast_response:
                    execution_log.append(f"⚡ FAST-TRACK: {fast_response}")
                    yield "\n".join(execution_log)
                    response = fast_response
                else:
                    # Get decision from LLM (Normal Loop)
                    yield "\n".join(execution_log) + f"\n🧠 Pensando paso {current_step+1}..."
                    response = llm_client.get_response(plan_prompt)
                    
                    if "Error details:" in response:
                        if "401" in response or "limit" in response.lower() or "token" in response.lower():
                            msg = f"\n⚠️ ERROR CRÍTICO LLM: {response}\n\nNo puedo usar la IA ahora (posible límite de tokens o error de sesión).\nOperando en MODO MANUAL. Por favor, asegúrate de enviar comandos directos o links."
                            execution_log.append(msg)
                            yield "\n".join(execution_log)
                            return
            else:
                # Get decision from LLM
                # Yield "Thinking..." state
                yield "\n".join(execution_log) + f"\n🧠 Pensando paso {current_step+1}..."
                response = llm_client.get_response(plan_prompt)
                
                if "Error details:" in response:
                    msg = f"\n⚠️ ERROR LLM: {response}"
                    execution_log.append(msg)
                    yield "\n".join(execution_log)
                    return
            
            execution_log.append(f"🧠 PENSAMIENTO ({current_step+1}): {response}")
            yield "\n".join(execution_log)
            
            # Parse Command
            command = self._parse_command(response)
            
            if not command:
                execution_log.append(f"⚠️ No entendí comando, reintentando...")
                plan_prompt += f"\nLast response was invalid. Please use a valid tool format."
                current_step += 1
                continue
            
            cmd_type, cmd_args = command
            
            # Loop Detection
            action_signature = f"{cmd_type}:{cmd_args}"
            if len(recent_actions) >= 3 and all(a == action_signature for a in recent_actions[-3:]):
                execution_log.append(f"⚠️ BUCLE DETECTADO: Intentando algo diferente...")
                plan_prompt += f"\nSYSTEM WARNING: You are repeatedly performing {action_signature}. Stop this immediately and try a different approach or conclude."
                current_step += 1
                continue
            recent_actions.append(action_signature)
            
            if cmd_type == "FINAL_ANSWER":
                yield "\n".join(execution_log) + f"\n🤖 {cmd_args}"
                return
            
            # Execute Tool
            # Yield "Acting..." state
            yield "\n".join(execution_log) + f"\n⚡ Ejecutando: {cmd_type}..."
            tool_result = self._execute_tool(cmd_type, cmd_args)
            execution_log.append(f"⚡ ACCIÓN ({cmd_type}): {tool_result}")
            yield "\n".join(execution_log)
            
            # Update Context for next step
            plan_prompt += f"\nSTEP {current_step+1} RESULT: {tool_result}\nNext step command?"
            current_step += 1
            
        yield "\n".join(execution_log) + "\n⚠️ Límite de pasos alcanzado (Safety Stop)."

    def _parse_command(self, response):
        """
        Extracts command from response.
        Expecting format: COMMAND: args
        """
        response = response.strip()
        
        # Simple parsing based on keywords
        if "BROWSER_GO_TO:" in response:
            return "BROWSER_GO_TO", response.split("BROWSER_GO_TO:")[1].strip()
        
        elif "BROWSER_SCRAPE" in response: # No args needed
            return "BROWSER_SCRAPE", ""
            
        elif "SEARCH_LINKEDIN:" in response:
            return "SEARCH_LINKEDIN", response.split("SEARCH_LINKEDIN:")[1].strip()
            
        elif "PC_OPEN_APP:" in response:
            return "PC_OPEN_APP", response.split("PC_OPEN_APP:")[1].strip()
            
        elif "PC_WRITE_FILE:" in response:
            return "PC_WRITE_FILE", response.split("PC_WRITE_FILE:")[1].strip()
            
        elif "GOOGLE_ASK_GEMINI:" in response:
            return "GOOGLE_ASK_GEMINI", response.split("GOOGLE_ASK_GEMINI:")[1].strip()
            
        elif "GOOGLE_OPEN_SHEET" in response:
            return "GOOGLE_OPEN_SHEET", ""
            
        elif "GOOGLE_CREATE_DOC" in response:
            return "GOOGLE_CREATE_DOC", ""
            
        elif "AIRTABLE_GO_TO" in response:
            return "AIRTABLE_GO_TO", ""

        elif "JOIN_MEETING:" in response:
            return "JOIN_MEETING", response.split("JOIN_MEETING:")[1].strip()

        elif "START_LISTENING" in response:
            return "START_LISTENING", ""

        elif "EXTRACT_LEAD_DATA" in response: # Also handle when it appears without args
            return "EXTRACT_LEAD_DATA", ""

        elif "FINAL_ANSWER:" in response:
            return "FINAL_ANSWER", response.split("FINAL_ANSWER:")[1].strip()
            
        return None

    def _fast_track_analysis(self, user_request):
        """
        Quickly scans request for URLs or direct research intent.
        """
        req_lower = user_request.strip().lower()
        
        # 1. Detect Meetings (More aggressive)
        meeting_domains = ["meet.google.com", "zoom.us", "teams.microsoft.com"]
        if any(dom in req_lower for dom in meeting_domains):
            # Extract URL (even if surrounded by text)
            for word in user_request.split():
                clean_word = word.strip().strip(".,()[]{}'\"")
                if any(dom in clean_word.lower() for dom in meeting_domains):
                    return f"JOIN_MEETING: {clean_word}"
        
        # 2. Detect Google Docs / Sheets
        if "docs.google.com" in req_lower:
            for word in user_request.split():
                clean_word = word.strip().strip(".,()[]{}'\"")
                if "docs.google.com" in clean_word:
                    return f"BROWSER_GO_TO: {clean_word}"
        
        if "sheets.google.com" in req_lower or "hoja de calculo" in req_lower or "abrir sheets" in req_lower:
            return "GOOGLE_OPEN_SHEET"

        # 3. Detect Direct Research (Tokens optimization)
        research_keywords = ["investiga", "averigua", "busca informacion", "research", "preguntar a gemini", "abrir gemini"]
        if any(kw in req_lower for kw in research_keywords):
            # Extract topic if possible
            topic = user_request
            for kw in research_keywords:
                if kw in req_lower:
                    topic = user_request.lower().replace(kw, "").strip()
                    break
            return f"GOOGLE_ASK_GEMINI: {topic if topic else user_request}"

        # 4. LinkedIn Search (Native Shortcut)
        if "buscar en linkedin a" in req_lower:
            name = req_lower.split("buscar en linkedin a")[1].strip()
            return f"SEARCH_LINKEDIN: {name}"

        return None

    def _execute_tool(self, cmd_type, args):
        try:
            if cmd_type == "BROWSER_GO_TO":
                return browser_tools.go_to_url(args)
            elif cmd_type == "BROWSER_SCRAPE":
                return browser_tools.scrape_page_content()
            elif cmd_type == "SEARCH_LINKEDIN":
                return browser_tools.search_profile(args)
            
            # Google Tools
            elif cmd_type == "GOOGLE_OPEN_SHEET":
                return browser_tools.go_to_url("https://sheets.google.com")
            elif cmd_type == "GOOGLE_CREATE_DOC":
                return browser_tools.go_to_url("https://docs.google.com/create")
            elif cmd_type == "GOOGLE_ASK_GEMINI":
                # Just go to Gemini, user interacts or we automate further later
                return browser_tools.go_to_url(f"https://gemini.google.com/app?q={urllib.parse.quote(args)}")
                
            # Airtable Tools
            elif cmd_type == "AIRTABLE_GO_TO":
                return browser_tools.go_to_url("https://airtable.com")
                
            elif cmd_type == "PC_OPEN_APP":
                return pc_tools.open_application(args)
            elif cmd_type == "PC_WRITE_FILE":
                # Expecting path|content, be careful with splitting
                if "|" in args:
                    path, content = args.split("|", 1)
                    return pc_tools.write_file(path.strip(), content.strip())
                return "Error: PC_WRITE_FILE requires path|content format"

            # Meeting Tools
            elif cmd_type == "JOIN_MEETING":
                # Navigate then automate join (Meet or Zoom) then listen
                nav_result = browser_tools.go_to_url(args)
                driver = browser_tools.get_driver()
                
                if "zoom.us" in args.lower():
                    join_result = browser_tools.automate_zoom_join(driver)
                else:
                    # Default to Google Meet automation
                    join_result = browser_tools.automate_google_meet_join(driver)
                
                listen_result = self.meeting_assistant.start_listening_flow()
                return f"{nav_result} | {join_result} | {listen_result}"

            elif cmd_type == "START_LISTENING":
                return self.meeting_assistant.start_listening_flow()

            elif cmd_type == "STOP_LISTENING":
                return self.meeting_assistant.stop_listening_flow()

            elif cmd_type == "EXTRACT_LEAD_DATA":
                lead_data = browser_tools.scrape_linkedin_lead_data()
                if "error" in lead_data:
                    return f"❌ Error Extracting Data: {lead_data['error']}"
                
                # Format response for LLM
                formatted_data = json.dumps(lead_data, indent=2, ensure_ascii=False)
                return f"✅ Lead Data Extracted Successfully:\n{formatted_data}"
                
            return "Unknown command"
        except Exception as e:
            return f"Error executing {cmd_type}: {str(e)}"
