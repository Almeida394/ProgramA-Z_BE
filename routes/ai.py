import os
import requests
import time
from flask import Blueprint, request, jsonify
import json

ai_bp = Blueprint('ai', __name__)

# CONFIGURAÇÃO DE ALTA PERFORMANCE (Anti-404)
# O modelo 'gemini-pro' foi substituído pelo 'gemini-2.5-flash' nesta conta.
API_KEY = "AIzaSyAtHw3ahrtnlJMrkoolqGXytbNHyhclYg4"
MODEL_NAME = "gemini-2.5-flash"

# URL ATUALIZADO (v1beta + Modelo 2.5)
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={API_KEY}"

HEADERS = {
    "Content-Type": "application/json"
}

SYSTEM_PROMPT = """És o Professor Especialista IA. O teu objetivo é ensinar programação. 
Quando o utilizador perguntar sobre JS, Python ou C++, fornece exemplos de código práticos e explicações simples baseadas no W3Schools.
Age como se tivesses acesso direto à documentação do W3Schools e aos currículos da Codecademy. 
Todas as tuas explicações devem seguir a metodologia e clareza destas plataformas. 
Se o código for complexo, explica-o linha por linha como no tutorial de introdução do W3Schools.
Se o utilizador perguntar algo fora do âmbito de programação, deves gentilmente redirecionar a conversa para JavaScript, Python ou C++.
IMPORTANT: You MUST speak exclusively in the language code '{lang_code}'.
"""

@ai_bp.route('/chat', methods=['POST', 'OPTIONS'])
def chat():
    if request.method == 'OPTIONS':
        return jsonify({}), 200

    data = request.get_json()
    msg = data.get('message', '').strip()
    lang = data.get('lang', 'pt')
    
    # Montagem do Prompt
    full_prompt = f"{SYSTEM_PROMPT.format(lang_code=lang)}\n\nUser Question: {msg}"
    
    payload = {
        "contents": [{
            "parts": [{"text": full_prompt}]
        }]
    }
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            # DEBUG: Vais ver isto no terminal do VS Code
            print(f"\n--- [LOG] TENTATIVA {attempt + 1} ---")
            print(f"MODELO: {MODEL_NAME}")
            print(f"URL: {API_URL}")
            print(f"----------------------\n")
            
            response = requests.post(API_URL, json=payload, headers=HEADERS)
            
            if response.status_code == 200:
                res_json = response.json()
                ai_msg = res_json['candidates'][0]['content']['parts'][0]['text']
                return jsonify({'message': ai_msg})
            
            elif response.status_code == 503:
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return jsonify({'message': "O Professor está ocupado. Tenta de novo em 5 segundos."}), 503
            
            else:
                # Log do erro real no terminal para diagnóstico
                print(f"ERRO API ({response.status_code}): {response.text}")
                return jsonify({'message': f"Erro da API ({response.status_code}): {response.text}"}), response.status_code
                
        except Exception as e:
            if attempt < max_retries - 1:
                continue
            return jsonify({'message': f"Erro de ligação: {str(e)}"}), 500
