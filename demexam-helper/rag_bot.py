import os
import chromadb
import requests
from flask import Flask, request, jsonify, render_template_string

# ===== НАСТРОЙКИ ДЛЯ СЛАБЫХ ПК =====
MODEL = "qwen2.5:0.5b"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
MAX_CONTEXT_CHARS = 2000
N_RESULTS = 2
PORT = 8080

def split_into_chunks(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []
    step = chunk_size - overlap
    for i in range(0, len(text), step):
        chunk = text[i:i + chunk_size]
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def load_knowledge_base():
    client = chromadb.PersistentClient(path="./chroma_db")
    try:
        collection = client.get_collection("demexam_knowledge")
        if collection.count() > 0:
            print(f"✅ База уже загружена ({collection.count()} чанков)")
            return collection
    except Exception:
        pass
    
    collection = client.get_or_create_collection("demexam_knowledge")
    documents, ids, metadatas = [], [], []
    
    for filename in os.listdir("knowledge_base"):
        if filename.endswith(".txt"):
            filepath = os.path.join("knowledge_base", filename)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            for i, chunk in enumerate(split_into_chunks(text)):
                documents.append(chunk)
                ids.append(f"{filename}_chunk_{i}")
                metadatas.append({"source": filename})
    
    if documents:
        batch_size = 50
        for i in range(0, len(documents), batch_size):
            collection.add(
                documents=documents[i:i+batch_size],
                ids=ids[i:i+batch_size],
                metadatas=metadatas[i:i+batch_size]
            )
        print(f"✅ Загружено чанков: {len(documents)}")
    return collection

def ask_ollama(question, context):
    if len(context) > MAX_CONTEXT_CHARS:
        context = context[:MAX_CONTEXT_CHARS] + "..."
    prompt = f"""Отвечай кратко на русском, используя контекст.
Контекст: {context}
Вопрос: {question}
Ответ:"""
    try:
        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.3, "num_predict": 200, "num_ctx": 1024}
            },
            timeout=30
        )
        return resp.json().get("response", "Ошибка запроса")
    except Exception as e:
        return f"Ошибка: {e}. Запустите 'ollama serve'"

app = Flask(__name__)
collection = load_knowledge_base()

HTML = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>ИИ-помощник (light)</title>
<style>
body{font-family:Arial;max-width:800px;margin:0 auto;padding:15px;background:#f5f7fa}
h1{color:#2c5364;font-size:1.3em}
.chat{border:1px solid #ccc;padding:15px;height:450px;overflow-y:auto;background:white;border-radius:8px}
.msg{margin:8px 0;padding:10px;border-radius:8px;font-size:0.95em}
.user{background:#e3f2fd;margin-left:40px}
.bot{background:#f1f8e9;margin-right:40px}
.sources{font-size:0.8em;color:#666;margin-top:5px}
input{width:70%;padding:8px;border-radius:5px;border:1px solid #ccc}
button{padding:8px 16px;background:#2c5364;color:white;border:none;border-radius:5px;cursor:pointer}
button:disabled{background:#999}
</style></head><body>
<h1>🤖 ИИ-помощник демэкзамена (light)</h1>
<div class="chat" id="chat"></div>
<input type="text" id="msg" placeholder="Вопрос по демэкзамену...">
<button id="btn" onclick="send()">Отправить</button>
<script>
async function send(){
  const input=document.getElementById('msg'),chat=document.getElementById('chat'),btn=document.getElementById('btn');
  const text=input.value.trim();if(!text)return;
  chat.innerHTML+='<div class="msg user"><b>👨‍🎓</b> '+text+'</div>';
  chat.innerHTML+='<div class="msg bot" id="loading">🤖 Думаю...</div>';
  chat.scrollTop=chat.scrollHeight;input.value='';btn.disabled=true;
  try{
    const resp=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:text})});
    const data=await resp.json();
    document.getElementById('loading').remove();
    const sources=data.sources?'<div class="sources">📚 '+data.sources.join(', ')+'</div>':'';
    chat.innerHTML+='<div class="msg bot"><b>🤖</b> '+data.answer+sources+'</div>';
  }catch(e){document.getElementById('loading').innerHTML='❌ Ошибка соединения';}
  btn.disabled=false;chat.scrollTop=chat.scrollHeight;
}
document.getElementById('msg').addEventListener('keypress',e=>{if(e.key==='Enter')send();});
</script></body></html>"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/ask', methods=['POST'])
def ask():
    question = request.json['question']
    results = collection.query(query_texts=[question], n_results=N_RESULTS)
    context = "\n---\n".join(results["documents"][0])
    sources = list(set(results["ids"][0]))
    answer = ask_ollama(question, context)
    return jsonify({'answer': answer, 'sources': sources})

if __name__ == '__main__':
    print(f"🚀 Помощник запущен: http://localhost:{PORT}")
    print(f"📦 Модель: {MODEL}")
    app.run(host='127.0.0.1', port=PORT, debug=False, threaded=False)
