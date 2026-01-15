"""
Worker de background para processamento de mensagens agendadas.
Utiliza APScheduler para verificar a cada 30 segundos se existem
mensagens prontas para envio.
"""

import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler

import database
import uazapi_client

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Instância global do scheduler
scheduler: BackgroundScheduler = None


def processar_agendamentos() -> None:
    """
    Função principal do worker.
    Busca agendamentos pendentes e envia as mensagens via API.
    """
    try:
        # Busca agendamentos prontos para envio
        pendentes = database.buscar_pendentes()
        
        if not pendentes:
            return
        
        logger.info(f"[WORKER] Encontrados {len(pendentes)} agendamento(s) pendente(s)")
        
        for agendamento in pendentes:
            agendamento_id = agendamento['id']
            numero = agendamento['numero']
            mensagem = agendamento['mensagem']
            
            logger.info(f"[WORKER] Processando agendamento #{agendamento_id}")
            
            # Envia a mensagem via API
            resultado = uazapi_client.send_text(numero, mensagem)
            
            if resultado.get('success'):
                # Atualiza status para 'enviado'
                database.atualizar_status(agendamento_id, 'enviado')
                logger.info(f"[WORKER] ✓ Agendamento #{agendamento_id} enviado com sucesso")
            else:
                # Atualiza status para 'erro'
                database.atualizar_status(agendamento_id, 'erro')
                erro = resultado.get('error', 'Erro desconhecido')
                logger.error(f"[WORKER] ✗ Agendamento #{agendamento_id} falhou: {erro}")
                
    except Exception as e:
        logger.error(f"[WORKER] Erro no processamento: {str(e)}")


def iniciar_scheduler() -> BackgroundScheduler:
    """
    Inicia o scheduler de background.
    
    Returns:
        Instância do scheduler
    """
    global scheduler
    
    if scheduler is not None and scheduler.running:
        logger.warning("[WORKER] Scheduler já está em execução")
        return scheduler
    
    scheduler = BackgroundScheduler()
    
    # Adiciona o job para executar a cada 30 segundos
    scheduler.add_job(
        processar_agendamentos,
        'interval',
        seconds=30,
        id='processar_agendamentos',
        name='Processar mensagens agendadas',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("[WORKER] Scheduler iniciado - verificando a cada 30 segundos")
    
    return scheduler


def parar_scheduler() -> None:
    """Para o scheduler de background."""
    global scheduler
    
    if scheduler is not None and scheduler.running:
        scheduler.shutdown()
        logger.info("[WORKER] Scheduler parado")
        scheduler = None


if __name__ == '__main__':
    # Teste do worker em modo standalone
    print("Iniciando worker em modo de teste...")
    database.init_db()
    
    # Executa uma vez para testar
    processar_agendamentos()
    
    print("Worker testado com sucesso!")
