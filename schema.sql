CREATE DATABASE IF NOT EXISTS gleca_db;
USE gleca_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lessons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    video_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lesson_id INT,
    question_text TEXT NOT NULL,
    option_a VARCHAR(200) NOT NULL,
    option_b VARCHAR(200) NOT NULL,
    option_c VARCHAR(200) NOT NULL,
    option_d VARCHAR(200) NOT NULL,
    correct_option CHAR(1) NOT NULL, -- 'A', 'B', 'C', 'D'
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
);

CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    lesson_id INT,
    score INT NOT NULL,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
);

-- Insert some dummy data for testing
INSERT IGNORE INTO lessons (id, title, description, video_url) VALUES 
(1, 'Introdução ao Sistema Gleca', 'Visão geral do sistema de gestão de saúde pública.', 'https://www.youtube.com/embed/dQw4w9WgXcQ'),
(2, 'Cadastro de Pacientes', 'Aprenda a cadastrar e gerenciar pacientes no sistema.', 'https://www.youtube.com/embed/dQw4w9WgXcQ');

INSERT IGNORE INTO questions (lesson_id, question_text, option_a, option_b, option_c, option_d, correct_option) VALUES
(1, 'Qual o principal objetivo do Gleca?', 'Gestão de estoque', 'Gestão de saúde pública', 'Edição de vídeo', 'Rede social', 'B'),
(1, 'Onde fica o menu principal?', 'No rodapé', 'Na lateral esquerda', 'Não existe menu', 'No topo à direita', 'B'),
(2, 'Qual campo é obrigatório no cadastro?', 'Apelido', 'Cor favorita', 'CPF', 'Signo', 'C');
