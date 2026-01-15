"""
Módulo de banco de dados SQLite para o sistema de agendamento.
Gerencia a tabela de agendamentos e operações CRUD.
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any

DATABASE_NAME = 'agendamentos.db'


def get_connection() -> sqlite3.Connection:
    """Cria e retorna uma conexão com o banco de dados."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row  # Permite acesso por nome de coluna
    return conn


def init_db() -> None:
    """
    Inicializa o banco de dados, criando a tabela de agendamentos
    se ela não existir.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT NOT NULL,
            mensagem TEXT NOT NULL,
            data_envio TEXT NOT NULL,
            status TEXT DEFAULT 'pendente',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("[DB] Banco de dados inicializado com sucesso.")


def criar_agendamento(numero: str, mensagem: str, data_envio: str) -> int:
    """
    Cria um novo agendamento no banco de dados.
    
    Args:
        numero: Número de telefone no formato brasileiro (ex: 5511999998888)
        mensagem: Texto da mensagem a ser enviada
        data_envio: Data e hora do envio no formato YYYY-MM-DD HH:MM:SS
    
    Returns:
        ID do agendamento criado
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO agendamentos (numero, mensagem, data_envio)
        VALUES (?, ?, ?)
    ''', (numero, mensagem, data_envio))
    
    agendamento_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    print(f"[DB] Agendamento #{agendamento_id} criado para {data_envio}")
    return agendamento_id


def listar_agendamentos() -> List[Dict[str, Any]]:
    """
    Lista todos os agendamentos ordenados por data de envio.
    
    Returns:
        Lista de dicionários com os dados dos agendamentos
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, numero, mensagem, data_envio, status, created_at
        FROM agendamentos
        ORDER BY data_envio DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def buscar_pendentes() -> List[Dict[str, Any]]:
    """
    Busca agendamentos pendentes que já passaram do horário de envio.
    
    Returns:
        Lista de agendamentos prontos para envio
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute('''
        SELECT id, numero, mensagem, data_envio, status
        FROM agendamentos
        WHERE data_envio <= ? AND status = 'pendente'
        ORDER BY data_envio ASC
    ''', (agora,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def atualizar_status(agendamento_id: int, status: str) -> bool:
    """
    Atualiza o status de um agendamento.
    
    Args:
        agendamento_id: ID do agendamento
        status: Novo status ('pendente', 'enviado', 'erro')
    
    Returns:
        True se atualizado com sucesso, False caso contrário
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE agendamentos
        SET status = ?
        WHERE id = ?
    ''', (status, agendamento_id))
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return affected > 0


def deletar_agendamento(agendamento_id: int) -> bool:
    """
    Remove um agendamento do banco de dados.
    
    Args:
        agendamento_id: ID do agendamento a ser removido
    
    Returns:
        True se removido com sucesso, False caso contrário
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM agendamentos WHERE id = ?', (agendamento_id,))
    
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return affected > 0


if __name__ == '__main__':
    # Inicializa o banco ao executar diretamente
    init_db()
