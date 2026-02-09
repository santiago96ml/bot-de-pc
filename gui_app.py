import gradio as gr
import llm_client
import audio_transcriber
import neuronal_core
import browser_tools
import os
import config # Added import for config

import video_analyzer

def process_input(audio_path, text_input, video_path, history, account_selection, state=None):
    """
    Main handler for GUI inputs.
    """
    user_message = ""
    
    # 0. Handle Account Switching
    active_cookie = None
    if account_selection == "Personal (Config)":
        active_cookie = config.LI_AT_COOKIE_PERSONAL or config.LI_AT_COOKIE
    elif account_selection == "Empresa (Config)":
        active_cookie = config.LI_AT_COOKIE_COMPANY
    
    # Perform login switch if needed (and if we have a valid cookie)
    # Ideally we check if the current session matches the requested one, but for now we force switch if explicit.
    if active_cookie and "COOKIE:" not in text_input: # Don't override if user is setting cookie manually
         try:
             # Basic check to see if we are already handling a "continue"
             # If just starting, we apply cookie.
             if not history: 
                browser_tools.login_with_cookie(browser_tools.get_driver(), active_cookie)
         except Exception as e:
             # Just log, don't crash core if browser fails here
             print(f"Auto-login warning: {e}")

    # 1. Transcribe Audio if present
    if audio_path:
        transcribed_text = audio_transcriber.transcribe_audio(audio_path)
        if "Error" in transcribed_text:
            bot_response = f"⚠️ {transcribed_text}"
            history.append({"role": "assistant", "content": bot_response})
            return history, history, None, "", None
        user_message = transcribed_text
        
    # 2. Video Input (if no audio or mixed)
    video_frames = []
    if video_path:
        user_message = f"[VIDEO SUBIDO: {os.path.basename(video_path)}]"
        # Extract frames
        video_frames = video_analyzer.extract_frames(video_path, interval=1.0)
        # We need to ask the LLM to interpret this
        # But wait, usually the user also types something like "Replicate this".
        # If text is present, append it.
        if text_input:
            user_message += f"\nInstrucción: {text_input}"
        elif audio_path:
             transcribed_text = audio_transcriber.transcribe_audio(audio_path)
             if "Error" not in transcribed_text:
                 user_message += f"\nInstrucción de Audio: {transcribed_text}"
                 
    # 2. Audio Input (if no video or mixed)
    elif audio_path:
        transcribed_text = audio_transcriber.transcribe_audio(audio_path)
        if "Error" in transcribed_text:
            bot_response = f"⚠️ {transcribed_text}"
            history.append({"role": "assistant", "content": bot_response})
            return history, history, None, "", None
        user_message = transcribed_text
        
    # 3. Text Input
    elif text_input:
        user_message = text_input
        
    if not user_message:
        return history, history, None, "", None

    # Get LLM Response via Neuronal Core
    try:
        core = neuronal_core.NeuronalCore()
        
        if video_frames:
            # First, analyze the video to get a textual plan
            analysis_prompt = """
            ANALIZA ESTE VIDEO:
            Describe paso a paso las acciones que realiza el usuario en la pantalla.
            Sé muy específico (ej: "Hizo click en el botón 'Buscar'", "Escribió 'Python'").
            Tu objetivo es generar una lista de instrucciones para que un bot replique estas acciones.
            """
            video_analysis = llm_client.get_response(analysis_prompt, images=video_frames)
            
            bot_response = f"🎥 **Análisis del Video:**\n{video_analysis}\n\n🧠 **Pensando cómo replicarlo...**"
            
            # Now pass this analysis to the core as the goal
            refined_goal = f"GOAL: Replicate these actions:\n{video_analysis}\n\nUser Context: {user_message}"
            
            # Consume generator for video path
            final_response = ""
            for update in core.think_and_act(refined_goal, active_profile=account_selection, max_steps=1000):
                final_response = update
                # Real-time update
                
                display_history = history + [
                    {"role": "user", "content": user_message},
                    {"role": "assistant", "content": f"🎥 **Analizando Video...**\n\n{final_response}"}
                ]
                
                # Yield display_history for chatbot, and history for state
                yield display_history, history, None, "", None

            # Final update to persistent history
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": f"🎥 **Análisis del Video:**\n{video_analysis}\n\n{final_response}"})
            
        else:
            # Normal text/audio flow
            
            # Check for cookie provision (Immediate action, no core needed if just cookie)
            if user_message.startswith("COOKIE:"):
                 cookie_val = user_message.split("COOKIE:", 1)[1].strip()
                 try:
                     res = browser_tools.load_cookies("linkedin.com", cookie_val)
                     bot_response = f"✅ {res}. Ahora di 'continuar' para reanudar."
                     
                     history.append({"role": "user", "content": user_message})
                     history.append({"role": "assistant", "content": bot_response})
                     
                     yield history, history, None, "", None
                     return
                 except Exception as e:
                     bot_response = f"❌ Error cargando cookie: {str(e)}"
                     history.append({"role": "user", "content": user_message})
                     history.append({"role": "assistant", "content": bot_response})
                     yield history, history, None, "", None
                     return

            bot_response = f"🚀 ¡Entendido! Iniciando ejecución...\n\n"
            
            # Execute with high limit via Generator
            for update in core.think_and_act(user_message, active_profile=account_selection, max_steps=1000):
                current_response = bot_response + update
                
                
                # Construct temporary display history (list of dicts)
                # history is format [{"role": "user", ...}, ...]
                current_interaction = [
                    {"role": "user", "content": user_message},
                    {"role": "assistant", "content": current_response}
                ]
                display_history = history + current_interaction
                
                yield display_history, history, None, "", None
            
            # Final response string
            bot_response += update
            
            # Check if execution stopped due to login or timeout
            if "🛑 DETENIDO: Se requiere inicio de sesión" in update:
                bot_response += "\n\n🔑 **SISTEMA:** Para continuar, escribe la cookie en el chat con el formato: `COOKIE: <valor>`"
            elif "⏳ TIEMPO EXCEDIDO" in update:
                bot_response += "\n\n⏱️ **SISTEMA:** ¿Cómo quieres proceder?"

    except Exception as e:
        bot_response = f"Error en el Núcleo Neuronal: {str(e)}"
    
    # Update persistent history (messages format)
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": bot_response})
    
    # Return final
    yield history, history, None, "", None

# Custom CSS for Premium Look
custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');

body, gradio-app {
    background: #0f172a !important;
    font-family: 'Outfit', sans-serif !important;
}

.gradio-container {
    max_width: 1400px !important;
    background: radial-gradient(circle at center, #1e293b 0%, #0f172a 100%);
}

#header-row {
    text-align: center;
    margin-bottom: 2rem;
    padding: 2rem;
    background: rgba(255, 255, 255, 0.03);
    border-radius: 20px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
}

#header-row h1 {
    font-weight: 600;
    background: linear-gradient(to right, #6366f1, #a855f7, #ec4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 3rem;
    margin: 0;
}

#header-row p {
    color: #94a3b8;
    font-size: 1.1rem;
    margin-top: 0.5rem;
}

.sidebar-panel {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    backdrop-filter: blur(10px);
}

.main-chat-panel {
    border: none !important;
    background: transparent !important;
}

/* Chatbot Styling */
.bubble-wrap {
    font-size: 1rem;
    line-height: 1.5;
}

.user-message {
    background: rgba(99, 102, 241, 0.2) !important;
    border: 1px solid rgba(99, 102, 241, 0.4) !important;
    border-radius: 12px 12px 0 12px !important;
}

.bot-message {
    background: rgba(30, 41, 59, 0.8) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px 12px 12px 0 !important;
}

/* Button Styling */
#submit-btn {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    border: none !important;
    color: white !important;
    font-weight: 600 !important;
    transition: all 0.3s ease;
    box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.39);
}

#submit-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(99, 102, 241, 0.5);
}

/* Inputs */
input, textarea {
    background: rgba(0, 0, 0, 0.2) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #f8fafc !important;
}
"""

with gr.Blocks() as app:
    
    with gr.Row(elem_id="header-row"):
        with gr.Column():
            gr.HTML("""
            <h1>🧠 Neuronal Core v2.0</h1>
            <p>Sistema Autónomo de Inteligencia Artificial con Navegación, Visión y Persistencia</p>
            """)

    with gr.Row():
        # Sidebar (Left)
        with gr.Column(scale=1, elem_classes="sidebar-panel"):
            gr.Markdown("### 🎛️ Centro de Comando")
            
            # Account Selector
            account_selector = gr.Dropdown(
                choices=["Personal (Config)", "Empresa (Config)", "Manual (Entrada)"],
                value="Personal (Config)",
                label="👤 Identidad Activa",
                interactive=True
            )
            
            audio_input = gr.Audio(sources=["microphone", "upload"], type="filepath", label="🎤 Instrucción de Voz")
            video_input = gr.Video(label="🎥 Aprendizaje Visual (Video)")
            
            gr.Markdown("---")
            gr.Markdown("#### Estado del Sistema")
            status_indicator = gr.HTML('<div style="color: #4ade80; font-weight: bold;">● Sistema Online (Esperando)</div>')

        # Main Chat (Right)
        with gr.Column(scale=3, elem_classes="main-chat-panel"):
            # Output Area
            chatbot = gr.Chatbot(
                label="🧠 Pensamiento y Acción",
                height=500,
                # type="messages", # Implicit default in newer Gradio if data is dicts
                avatar_images=(None, "https://cdn-icons-png.flaticon.com/512/4712/4712027.png")
            )
            
            with gr.Row():
                txt_input = gr.Textbox(
                    placeholder="Escribe tu instrucción aquí...", 
                    label="Instrucción de Texto", 
                    scale=4,
                    show_label=False,
                    container=False
                )
                submit_btn = gr.Button(
                    "🚀 Ejecutar", 
                    variant="primary", 
                    scale=1, 
                    elem_id="submit-btn"
                )

    state = gr.State([]) # History state

    # Interaction logic
    submit_btn.click(
        fn=process_input,
        inputs=[audio_input, txt_input, video_input, chatbot, account_selector, state],
        outputs=[chatbot, state, audio_input, txt_input, video_input]
    )
    
    txt_input.submit(
        fn=process_input,
        inputs=[audio_input, txt_input, video_input, chatbot, account_selector, state],
        outputs=[chatbot, state, audio_input, txt_input, video_input]
    )

if __name__ == "__main__":
    # Theme and CSS now passed to launch as per Gradio 5.0+ best practices/warnings
    app.launch(
        server_name="127.0.0.1", 
        share=False,
        theme=gr.themes.Base(primary_hue="indigo", neutral_hue="slate"),
        css=custom_css
    )
