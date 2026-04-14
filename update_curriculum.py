import sqlite3
import json
from config import Config
from werkzeug.security import generate_password_hash

def populate_extended_data():
    conn = sqlite3.connect(Config.DATABASE)
    c = conn.cursor()

    # Get language IDs
    c.execute("SELECT id, name FROM languages")
    langs = {row[1]: row[0] for row in c.fetchall()}

    # --- JAVASCRIPT ---
    js_id = langs.get('JavaScript')
    if js_id:
        print("Feeding JS data...")
        js_modules = [
            (js_id, 1, 'JS: Introdução e Sintaxe', 'O ponto de partida para a Web.', '1h'),
            (js_id, 2, 'JS: Tipos de Dados e Variáveis', 'Let, const e manipulação de strings.', '1.5h'),
            (js_id, 3, 'JS: Controle de Fluxo', 'If, Else, Switch e Loops.', '2h'),
            (js_id, 4, 'JS: Funções e Objetos', 'Blocos reutilizáveis e POO básica.', '3h'),
            (js_id, 5, 'JS: Web APIs e JSON', 'Interação com o browser e storage.', '2.5h')
        ]
        for l_id, num, title, desc, dur in js_modules:
            c.execute("INSERT OR IGNORE INTO modules (language_id, number, title, description, duration) VALUES (?, ?, ?, ?, ?)", (l_id, num, title, desc, dur))
            # Get the ID regardless (inserted or existing)
            c.execute("SELECT id FROM modules WHERE language_id = ? AND number = ?", (l_id, num))
            mod_id = c.fetchone()[0]
            
            # Clear old lessons for this module
            c.execute("DELETE FROM lessons WHERE module_id = ?", (mod_id,))
            
            # Add 3 lessons per module
            val = [
                (mod_id, f'Lição {num}.1: Conceitos', '20m', 'teoria', f'<p>Conteúdo baseado em {title} tutorial do W3Schools.</p>', 1),
                (mod_id, f'Lição {num}.2: Prática', '30m', 'pratica', f'<p>Exercícios práticos de {title}.</p>', 2),
                (mod_id, f'Lição {num}.3: Quiz', '15m', 'quiz', f'<p>Avaliação de {title}.</p>', 3)
            ]
            c.executemany("INSERT INTO lessons (module_id, title, duration, type, content, order_num) VALUES (?, ?, ?, ?, ?, ?)", val)

    # --- PYTHON ---
    py_id = langs.get('Python')
    if py_id:
        print("Feeding Python data...")
        py_modules = [
            (py_id, 1, 'Python: Fundamentos', 'Sintaxe e variáveis.', '1h'),
            (py_id, 2, 'Python: Estruturas de Dados', 'Listas, Tuplas e Dicionários.', '2h'),
            (py_id, 3, 'Python: Funções e Módulos', 'Organização de código.', '2h'),
            (py_id, 4, 'Python: POO e Classes', 'Orientação a objetos.', '3h'),
            (py_id, 5, 'Python: File Handling e RegEx', 'Manipulação avançada.', '2.5h')
        ]
        for l_id, num, title, desc, dur in py_modules:
            c.execute("INSERT OR IGNORE INTO modules (language_id, number, title, description, duration) VALUES (?, ?, ?, ?, ?)", (l_id, num, title, desc, dur))
            c.execute("SELECT id FROM modules WHERE language_id = ? AND number = ?", (l_id, num))
            mod_id = c.fetchone()[0]
            c.execute("DELETE FROM lessons WHERE module_id = ?", (mod_id,))
            val = [
                (mod_id, f'Python {num}.1: Teoria', '20m', 'teoria', f'<p>Estudo de {title}.</p>', 1),
                (mod_id, f'Python {num}.2: Hands-on', '40m', 'pratica', f'<p>Prática de {title}.</p>', 2),
                (mod_id, f'Python {num}.3: Teste', '15m', 'quiz', f'<p>Check de conhecimento {title}.</p>', 3)
            ]
            c.executemany("INSERT INTO lessons (module_id, title, duration, type, content, order_num) VALUES (?, ?, ?, ?, ?, ?)", val)

    # --- C++ ---
    cpp_id = langs.get('C++')
    if cpp_id:
        print("Feeding C++ data...")
        cpp_modules = [
            (cpp_id, 1, 'C++: Sintaxe e Output', 'Primeiros passos em performance.', '1h'),
            (cpp_id, 2, 'C++: Estruturas de Dados Básicas', 'Arrays e Strings.', '2h'),
            (cpp_id, 3, 'C++: Pointers e Referências', 'Gestão de memória.', '3h'),
            (cpp_id, 4, 'C++: Classes e Herança', 'POO em C++.', '3.5h'),
            (cpp_id, 5, 'C++: Bibliotecas Standard (STL)', 'Vectores e Maps.', '3h')
        ]
        for l_id, num, title, desc, dur in cpp_modules:
            c.execute("INSERT OR IGNORE INTO modules (language_id, number, title, description, duration) VALUES (?, ?, ?, ?, ?)", (l_id, num, title, desc, dur))
            c.execute("SELECT id FROM modules WHERE language_id = ? AND number = ?", (l_id, num))
            mod_id = c.fetchone()[0]
            c.execute("DELETE FROM lessons WHERE module_id = ?", (mod_id,))
            val = [
                (mod_id, f'C++ {num}.1: Core', '25m', 'teoria', f'<p>Tópicos de {title}.</p>', 1),
                (mod_id, f'C++ {num}.2: Codificação', '45m', 'pratica', f'<p>Implementação de {title}.</p>', 2),
                (mod_id, f'C++ {num}.3: Quiz', '15m', 'quiz', f'<p>Quiz de {title}.</p>', 3)
            ]
            c.executemany("INSERT INTO lessons (module_id, title, duration, type, content, order_num) VALUES (?, ?, ?, ?, ?, ?)", val)

    # --- PROJECTS ---
    print("Feeding Projects...")
    # Clear existing projects
    c.execute("DELETE FROM projects")
    projects_list = [
        (js_id, 'Weather App (Web)', 'Práticos', 'Médio', 'App que consome OpenWeather API.'),
        (js_id, 'E-commerce Frontend', 'Universitários', 'Difícil', 'Loja completa com carrinho.'),
        (js_id, 'Game: Flappy Bird Clone', 'Práticos', 'Fácil', 'Jogo simples em Canvas.'),
        (py_id, 'Data Analyzer (Pandas)', 'Avançados', 'Médio', 'Analisa CSVs e gera gráficos.'),
        (py_id, 'Discord Bot Multi-task', 'Práticos', 'Fácil', 'Bot para moderar canais.'),
        (py_id, 'TensorFlow Image Classifier', 'Universitários', 'Difícil', 'IA que reconhece objetos.'),
        (cpp_id, 'Memory Manager', 'Avançados', 'Difícil', 'Gestor de memória customizado.'),
        (cpp_id, 'Socket Chat Server', 'Universitários', 'Médio', 'Chat via TCP/IP.'),
        (cpp_id, 'Bank System CLI', 'Práticos', 'Fácil', 'Gestão de contas bancárias.')
    ]
    c.executemany("INSERT INTO projects (language_id, name, category, difficulty, description) VALUES (?, ?, ?, ?, ?)", projects_list)

    conn.commit()
    conn.close()
    print("Update completed.")

if __name__ == '__main__':
    populate_extended_data()
