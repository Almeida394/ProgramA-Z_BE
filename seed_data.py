import sqlite3
import json
from config import Config
from werkzeug.security import generate_password_hash

def init_db():
    conn = sqlite3.connect(Config.DATABASE)
    c = conn.cursor()

    # Create tables
    print("Creating schema...")
    c.executescript('''
    DROP TABLE IF EXISTS user_challenges;
    DROP TABLE IF EXISTS challenges;
    DROP TABLE IF EXISTS projects;
    DROP TABLE IF EXISTS user_certifications;
    DROP TABLE IF EXISTS certifications;
    DROP TABLE IF EXISTS user_progress;
    DROP TABLE IF EXISTS lessons;
    DROP TABLE IF EXISTS modules;
    DROP TABLE IF EXISTS languages;
    DROP TABLE IF EXISTS users;

    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        verification_code TEXT,
        is_verified BOOLEAN DEFAULT 0,
        xp INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE languages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        icon TEXT,
        color TEXT,
        tags TEXT
    );

    CREATE TABLE modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language_id INTEGER,
        number INTEGER,
        title TEXT,
        description TEXT,
        duration TEXT,
        FOREIGN KEY (language_id) REFERENCES languages (id)
    );

    CREATE TABLE lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_id INTEGER,
        title TEXT,
        duration TEXT,
        type TEXT, -- teoria, pratica, quiz
        content TEXT,
        order_num INTEGER,
        FOREIGN KEY (module_id) REFERENCES modules (id)
    );

    CREATE TABLE user_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        lesson_id INTEGER,
        completed BOOLEAN DEFAULT 0,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (lesson_id) REFERENCES lessons (id),
        UNIQUE(user_id, lesson_id)
    );

    CREATE TABLE certifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language_id INTEGER,
        level TEXT, -- Fundamentos, Avançado, Universitário, Mestre
        name TEXT,
        requirements_json TEXT,
        FOREIGN KEY (language_id) REFERENCES languages (id)
    );

    CREATE TABLE user_certifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        certification_id INTEGER,
        unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (certification_id) REFERENCES certifications (id),
        UNIQUE(user_id, certification_id)
    );

    CREATE TABLE projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        language_id INTEGER,
        name TEXT,
        category TEXT, -- Universitários, Práticos, Avançados, Open Source
        difficulty TEXT, -- Fácil, Médio, Difícil
        description TEXT,
        FOREIGN KEY (language_id) REFERENCES languages (id)
    );

    CREATE TABLE challenges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        difficulty TEXT,
        xp INTEGER,
        languages_json TEXT
    );

    CREATE TABLE user_challenges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        challenge_id INTEGER,
        completed BOOLEAN DEFAULT 0,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (challenge_id) REFERENCES challenges (id),
        UNIQUE(user_id, challenge_id)
    );
    ''')

    # Seed Users
    print("Seeding Users...")
    pw_hash = generate_password_hash("password123")
    c.execute("INSERT INTO users (username, email, password_hash, xp, level) VALUES (?, ?, ?, ?, ?)", 
              ('Rodrigo_Almeida', 'rodrigo@example.com', pw_hash, 1250, 4))
    user_id = c.lastrowid
    # Seed Languages
    print("Seeding Languages...")
    languages = [
        ('JavaScript', '⚡', 'warning', '["Engine Architecture", "Event-Driven", "Enterprise Web"]'),
        ('Python', '🐍', 'success', '["Data Intelligence", "Automation", "Scalability"]'),
        ('C++', '⚙️', 'primary', '["High-Performance", "Systems Engineering", "Memory Optimization"]')
    ]
    lang_ids = {}
    for name, icon, color, tags in languages:
        c.execute("INSERT INTO languages (name, icon, color, tags) VALUES (?, ?, ?, ?)", (name, icon, color, tags))
        lang_ids[name] = c.lastrowid

    # Seed Modules and Lessons
    print("Seeding Modules and Lessons...")
    modules = [
        (lang_ids['JavaScript'], 1, 'Fundamentos do JavaScript Moderno', 'Arquitetura do motor JS, variáveis e tipos.', '2h'),
        (lang_ids['JavaScript'], 2, 'Controlo de Fluxo e Lógica', 'Estruturas condicionais, loops e padrões assíncronos.', '1.5h'),
        (lang_ids['JavaScript'], 3, 'Funções e Escopo', 'Arrow functions, closures e funções de alta ordem.', '2.5h'),
        (lang_ids['JavaScript'], 4, 'Manipulação de Dados e Objetos', 'Arrays, objetos literais e ES6+.', '3h')
    ]
    for lang_id, num, title, desc, duration in modules:
        c.execute("INSERT INTO modules (language_id, number, title, description, duration) VALUES (?, ?, ?, ?, ?)", 
                  (lang_id, num, title, desc, duration))
        mod_id = c.lastrowid
        
        # Add basic lessons for mod 1
        if num == 1:
            lessons = [
                (mod_id, 'Introdução ao Motor V8', '10m', 'teoria', '<p>Aprende como o Google Chrome executa o teu código.</p>', 1),
                (mod_id, 'Variáveis e Hoisting', '15m', 'pratica', '<p>Let, Const e o ciclo de vida das variáveis.</p>', 2),
                (mod_id, 'Tipos de Dados Primitivos', '20m', 'teoria', '<p>Strings, Numbers, Booleans e Objetos.</p>', 3),
                (mod_id, 'Operadores Lógicos', '20m', 'pratica', '<p>Comparações e operadores bitwise.</p>', 4),
                (mod_id, 'Quiz: Fundamentos', '15m', 'quiz', '<p>Testa os teus conhecimentos iniciais.</p>', 5),
                (mod_id, 'Desafio de Código: Início', '40m', 'pratica', '<p>Cria o teu primeiro script funcional.</p>', 6)
            ]
            for m_id, l_title, l_dur, l_type, l_cont, l_ord in lessons:
                c.execute("INSERT INTO lessons (module_id, title, duration, type, content, order_num) VALUES (?, ?, ?, ?, ?, ?)", 
                          (m_id, l_title, l_dur, l_type, l_cont, l_ord))
                l_id = c.lastrowid
                if l_ord <= 2:
                    c.execute("INSERT INTO user_progress (user_id, lesson_id, completed) VALUES (?, ?, 1)", (user_id, l_id))

    # Seed Certifications
    print("Seeding Certifications...")
    certs = [
        (lang_ids['JavaScript'], 'Iniciante', 'Fundamentos de JavaScript', '["Completar módulos base", "Entender escopo"]'),
        (lang_ids['Python'], 'Avançado', 'Python para Data Science', '["Manipulação de listas", "Logic optimization"]'),
        (lang_ids['C++'], 'Mestre', 'Alta Performance em C++', '["Gestão de memória", "Ponteiros avançados"]'),
    ]
    for l_id, level, name, reqs in certs:
        c.execute("INSERT INTO certifications (language_id, level, name, requirements_json) VALUES (?, ?, ?, ?)", (l_id, level, name, reqs))

    # Seed Projects
    print("Seeding Projects...")
    projects = [
        (lang_ids['JavaScript'], 'Rede Social com React', 'Web', 'Média', 'Desenvolvimento de um feed em tempo real.'),
        (lang_ids['JavaScript'], 'Gestor de Tarefas Pessoal', 'Web', 'Fácil', 'App de produtividade com localstorage.'),
        (lang_ids['Python'], 'Bot Sugestivo de Compras', 'AI', 'Média', 'Algoritmo de recomendação básico.'),
        (lang_ids['C++'], 'Motor de Jogo 2D', 'Games', 'Difícil', 'Engine para renderização de sprites e física.'),
    ]
    for l_id, name, cat, diff, desc in projects:
        c.execute("INSERT INTO projects (language_id, name, category, difficulty, description) VALUES (?, ?, ?, ?, ?)", (l_id, name, cat, diff, desc))

    # Seed Challenges
    print("Seeding Challenges...")
    challenges = [
        ('FizzBuzz Aprimorado', 'Implemente uma versão avançada do FizzBuzz com regras customizáveis e output formatado.', 'Fácil', 50, '["JavaScript", "Python"]'),
        ('Validador de Parênteses', 'Verifique se uma string com parênteses, colchetes e chaves está balanceada usando uma stack.', 'Média', 100, '["C++", "JavaScript"]'),
        ('Algoritmo de Ordenação', 'Implemente Merge Sort e Quick Sort. Compare performance com arrays de diferentes tamanhos.', 'Média', 120, '["Python", "C++"]'),
        ('Mini Interpretador', 'Crie um interpretador para uma linguagem simples com variáveis, operações e condicionais.', 'Difícil', 250, '["JavaScript", "Python", "C++"]')
    ]
    for title, desc, diff, xp, langs in challenges:
        c.execute("INSERT INTO challenges (title, description, difficulty, xp, languages_json) VALUES (?, ?, ?, ?, ?)", (title, desc, diff, xp, langs))

    conn.commit()
    conn.close()
    print("Database seeding completed.")

if __name__ == '__main__':
    init_db()
