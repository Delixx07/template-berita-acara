import json
import google.generativeai as genai

def to_hhmmss(seconds):
    """Mengubah detik menjadi format HH:MM:SS."""
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    return f"{hours:02}:{minutes:02}:{seconds:02}"

def generate_berita_acara(json_filepath):
    """
    Memproses file JSON transkrip, membuat transkrip terformat, dan 
    memanggil Gemini API untuk menghasilkan Berita Acara Percakapan.

    Args:
        json_filepath (str): Jalur ke file JSON yang diunggah.

    Returns:
        tuple: (hasil_llm_text, status_message)
    """
    
    try:
        with open(json_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        return None, f"ERROR: File tidak ditemukan di jalur {json_filepath}"
    except json.JSONDecodeError:
        return None, "ERROR: Gagal membaca file JSON. Pastikan format file benar."
    except Exception as e:
        return None, f"ERROR: Terjadi kesalahan saat membaca file: {e}"

    transkrip_list = []
    all_speakers = set()

    for segment in data.get('segments', []):
        try:
            start_time = to_hhmmss(segment['start'])
            speaker = segment['speaker']
            text = segment['text'].strip()
            
            all_speakers.add(speaker)
            
            # Format: [HH:MM:SS] - Speaker: Text
            transkrip_list.append(f"[{start_time}] - {speaker}: {text}")
        except KeyError:
            continue 

    transkrip_terformat = "\n".join(transkrip_list)
    
    speaker_list_formatted = "\n".join([
        f"{i+1}. {speaker} (Pihak {i+1})" 
        for i, speaker in enumerate(sorted(list(all_speakers)))
    ])
    
    if not speaker_list_formatted:
        speaker_list_formatted = "1. [Nama Speaker 1]\n2. [Nama Speaker 2]"

    prompt_llm = f"""
Role: You are a Professional Secretary specializing in creating Official Meeting Minutes (Berita Acara).
Task: Transform the provided raw transcript into a formal, structured Meeting Minutes document.

**FORMATTING INSTRUCTIONS (CRITICAL):**
1. Do **NOT** use Markdown (no bold/italic).
3. Strictly follow the structure provided below.

**CONTENT INSTRUCTIONS:**
- **Part I (DETAIL):** Determine the specific topic briefly.
- **Part III (CONTENT):** Copy the raw conversation EXACTLY as is (VERBATIM) with timestamps.
    - **CRITICAL:** Fix any typos, spelling errors, and incorrect punctuation.
    - Ensure the sentences are grammatically correct and readable.
    - Keep the timestamps and speaker names exactly as they appear.
- **Part IV (SUMMARY - CRITICAL):**
    - Create an **"Executive Summary"**.
    - **AVOID** chronological storytelling ("He said A, then she answered B").
    - **USE** passive/objective sentences that synthesize the facts.
    - **BAD Example:** "A bertanya kabar, lalu B menjawab dia sakit." (Too narrative)
    - **GOOD Example:** "Pembahasan ini mengenai kondisi kesehatan salah satu pihak yang sedang menurut akibat faktor cuaca." (Objective synthesis)
    - Focus on the **OUTCOME** or **CORE ESSENCE**, not the sequence of speaking.

==============================================
**[RAW TRANSCRIPT DATA]**

{transkrip_terformat}
==============================================

**[MANDATORY OUTPUT FORMAT]**

I. DETAIL ACARA
- Topik Percakapan: [Briefly determine the main topic]
- Hari/Tanggal: [If no data, fill "Belum Diketahui"]
- Jumlah Pembicara: {len(all_speakers)}

II. PIHAK YANG TERLIBAT
{speaker_list_formatted}

III. ISI KRONOLOGIS PERCAKAPAN
(Display the conversation text COMPLETELY and EXACTLY (VERBATIM) based on the timestamps.)
{transkrip_terformat}

IV. RINGKASAN/POKOK PEMBICARAAN
[Write a professional, concise 1-2 sentence summary capturing the main agenda and conclusion of the conversation.]
"""

    # --- 4. PANGGIL GEMINI API ---
    model_gemini = 'gemini-2.5-flash'
    try:
        # Panggilan API tidak perlu lagi mengirim api_key
        response = genai.GenerativeModel(model_gemini).generate_content(prompt_llm)
        hasil_llm = response.text
        return hasil_llm, "Sukses! Berita Acara berhasil dibuat."
        
    except Exception as e:
        # Error handling di sini akan menangkap masalah koneksi atau API Key yang belum dikonfigurasi
        return None, f"❌ Terjadi error saat memanggil API Gemini: {e}. Pastikan API Key (GEMINI_API_KEY) telah diset dengan benar di environment."

# Fungsi opsional untuk menampilkan transkrip format agar bisa dilihat pengguna
def format_transcript_only(json_filepath):
    """Hanya memformat transkrip untuk preview."""
    try:
        with open(json_filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        return "Gagal memuat file JSON."

    transkrip_list = []
    for segment in data.get('segments', []):
        try:
            start_time = to_hhmmss(segment['start'])
            speaker = segment['speaker']
            text = segment['text'].strip()
            transkrip_list.append(f"[{start_time}] - {speaker}: {text}")
        except KeyError:
            continue
            
    return "\n".join(transkrip_list)