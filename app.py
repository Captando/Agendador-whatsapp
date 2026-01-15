"""
Aplicação Flask principal para o Sistema de Agendamento de WhatsApp.
Fornece API REST e serve o frontend.
"""

import os
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify

import database
import scheduler

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicializa a aplicação Flask
app = Flask(__name__)


# ============================================================================
# ROTAS DA API
# ============================================================================

@app.route('/')
def index():
    """Serve a página principal do frontend."""
    return render_template('index.html')


@app.route('/api/agendamentos', methods=['GET'])
def listar_agendamentos():
    """
    Lista todos os agendamentos.
    
    Returns:
        JSON com lista de agendamentos
    """
    try:
        agendamentos = database.listar_agendamentos()
        return jsonify({
            'success': True,
            'data': agendamentos
        })
    except Exception as e:
        logger.error(f"[API] Erro ao listar agendamentos: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/agendamentos', methods=['POST'])
def criar_agendamento():
    """
    Cria um novo agendamento.
    
    Payload esperado:
    {
        "numero": "5511999998888",
        "mensagem": "Texto da mensagem",
        "data_envio": "2025-01-15 19:50:00"
    }
    
    Returns:
        JSON com o ID do agendamento criado
    """
    try:
        dados = request.get_json()
        
        # Validação dos campos obrigatórios
        if not dados:
            return jsonify({
                'success': False,
                'error': 'Payload JSON não fornecido'
            }), 400
        
        numero = dados.get('numero', '').strip()
        mensagem = dados.get('mensagem', '').strip()
        data_envio = dados.get('data_envio', '').strip()
        
        if not numero:
            return jsonify({
                'success': False,
                'error': 'Número é obrigatório'
            }), 400
        
        if not mensagem:
            return jsonify({
                'success': False,
                'error': 'Mensagem é obrigatória'
            }), 400
        
        if not data_envio:
            return jsonify({
                'success': False,
                'error': 'Data de envio é obrigatória'
            }), 400
        
        # Valida formato da data
        try:
            datetime.strptime(data_envio, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Formato de data inválido. Use: YYYY-MM-DD HH:MM:SS'
            }), 400
        
        # Cria o agendamento
        agendamento_id = database.criar_agendamento(numero, mensagem, data_envio)
        
        logger.info(f"[API] Agendamento #{agendamento_id} criado com sucesso")
        
        return jsonify({
            'success': True,
            'data': {
                'id': agendamento_id,
                'numero': numero,
                'mensagem': mensagem,
                'data_envio': data_envio,
                'status': 'pendente'
            }
        }), 201
        
    except Exception as e:
        logger.error(f"[API] Erro ao criar agendamento: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/agendamentos/<int:agendamento_id>', methods=['DELETE'])
def deletar_agendamento(agendamento_id):
    """
    Remove um agendamento pelo ID.
    
    Args:
        agendamento_id: ID do agendamento a ser removido
    
    Returns:
        JSON com status da operação
    """
    try:
        sucesso = database.deletar_agendamento(agendamento_id)
        
        if sucesso:
            logger.info(f"[API] Agendamento #{agendamento_id} removido")
            return jsonify({
                'success': True,
                'message': f'Agendamento #{agendamento_id} removido com sucesso'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Agendamento não encontrado'
            }), 404
            
    except Exception as e:
        logger.error(f"[API] Erro ao deletar agendamento: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ============================================================================
# INICIALIZAÇÃO
# ============================================================================

if __name__ == '__main__':
    # Inicializa o banco de dados
    database.init_db()
    
    # Inicia o worker de background
    scheduler.iniciar_scheduler()
    
    logger.info("[APP] Iniciando servidor Flask...")
    logger.info("[APP] Acesse: http://localhost:5000")
    
    try:
        # Inicia o servidor Flask
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False  # Debug=False para não conflitar com APScheduler
        )
    except KeyboardInterrupt:
        logger.info("[APP] Encerrando aplicação...")
        scheduler.parar_scheduler()
