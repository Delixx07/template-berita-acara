import os
import gradio as gr
import google.generativeai as genai
from llm_processor import generate_berita_acara

# ============================================================================
# KONFIGURASI API
# ============================================================================

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        print("✅ Konfigurasi API Key berhasil.")
    except Exception as e:
        print(f"❌ ERROR: Konfigurasi API Key gagal: {e}")
else:
    print("⚠️ PERINGATAN: GEMINI_API_KEY tidak ditemukan.")


# ============================================================================
# LOGIKA PEMROSESAN
# ============================================================================

def simple_process(json_file):
    if not GEMINI_API_KEY:
        return "❌ ERROR: API Key belum diset."
    if json_file is None:
        return "❌ ERROR: File JSON belum diunggah."
    
    hasil_llm, status_message = generate_berita_acara(json_file.name)
    
    if hasil_llm is None:
        return f"GAGAL MEMPROSES:\n{status_message}"
    
    return hasil_llm


# ============================================================================
# STYLING & THEME
# ============================================================================

CUSTOM_CSS = """
/* Background aplikasi */
body { background-color: #f4f6f9; }

/* Container utama */
#main-container {
    background-color: white;
    border-radius: 16px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
    padding: 30px;
    margin-top: 20px;
    border: 1px solid #eaeaea;
    max-width: 900px;
    margin-left: auto;
    margin-right: auto;
}

.header-title { text-align: center; margin-bottom: 5px; color: #2d3748; }
.header-desc { text-align: center; margin-bottom: 25px; color: #718096; font-size: 1.1em; }

.formal-output textarea {
    font-family: 'Courier New', Courier, monospace !important;
    font-size: 14px !important;
    line-height: 1.6 !important;
    background-color: #fffdf8 !important;
    color: #1a202c !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 8px !important;
    padding: 20px !important;
}

/* --- FIX TAMPILAN TOMBOL (ABSOLUTE FIX) --- */
/* Kita paksa tombol punya tinggi pixel yang sama dengan input file */
#process-btn {
    height: 220px !important;       /* SAMA DENGAN TINGGI FILE INPUT */
    width: 100% !important;
    font-size: 20px !important;     /* Huruf lebih besar */
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin-top: 0px !important;
}
"""

THEME = gr.themes.Soft(
    primary_hue="indigo",
    secondary_hue="slate",
    radius_size="lg",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui"]
)


# ============================================================================
# ANTARMUKA GRADIO
# ============================================================================

def create_interface():
    title = "Template Berita Acara"
    
    with gr.Blocks(theme=THEME, css=CUSTOM_CSS, title=title) as demo:
        with gr.Column(elem_id="main-container"):
            
            gr.Markdown(f"# 📄 {title}", elem_classes="header-title")
            
            with gr.Group():
                with gr.Row():
                    
                    file_input = gr.File(
                        label="Unggah File Transkrip (.json)",
                        file_types=[".json"],
                        type="filepath",
                        scale=3,
                        height=220,  
                        container=True
                    )
                    
                    
                    process_btn = gr.Button(
                        "✨ Proses Dokumen", 
                        variant="primary",
                        scale=1,
                        elem_id="process-btn" 
                    )
            
            gr.Markdown("### 📝 Berita Acara:")
            output_box = gr.Textbox(
                label="",
                placeholder="Hasil dokumen akan muncul di sini...",
                lines=20,
                show_copy_button=True,
                interactive=False,
                elem_classes="formal-output"
            )
            
            process_btn.click(
                fn=simple_process,
                inputs=[file_input],
                outputs=[output_box]
            )
    
    return demo

if __name__ == "__main__":
    demo = create_interface()
    demo.launch()