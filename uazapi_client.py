"""
Cliente para integração com a API uazapi.dev.
Responsável por enviar mensagens de WhatsApp via API.
"""

import os
import requests
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UazapiClient:
    """Cliente para a API uazapi.dev."""
    
    def __init__(self):
        """Inicializa o cliente com as credenciais do ambiente."""
        self.base_url = os.getenv('BASE_URL', 'https://api.uazapi.com')
        self.api_key = os.getenv('API_KEY', '')
        self.instance_id = os.getenv('INSTANCE_ID', '')
        
        if not self.api_key:
            logger.warning("[UAZAPI] API_KEY não configurada no arquivo .env")
        if not self.instance_id:
            logger.warning("[UAZAPI] INSTANCE_ID não configurado no arquivo .env")
    
    def send_text(self, numero: str, mensagem: str) -> Dict[str, Any]:
        """
        Envia uma mensagem de texto via WhatsApp.
        
        Args:
            numero: Número de telefone no formato brasileiro (ex: 5511999998888)
            mensagem: Texto da mensagem a ser enviada
        
        Returns:
            Dicionário com a resposta da API ou erro
        """
        # Monta a URL do endpoint
        url = f"{self.base_url}/send/text"
        
        # Headers da requisição
        headers = {
            'Content-Type': 'application/json',
            'token': self.api_key
        }
        
        # Payload conforme documentação da API
        payload = {
            "number": numero,
            "text": mensagem
        }
        
        try:
            logger.info(f"[UAZAPI] Enviando mensagem para {numero[:4]}***")
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            # Verifica se a requisição foi bem-sucedida
            if response.status_code == 200:
                logger.info(f"[UAZAPI] Mensagem enviada com sucesso para {numero[:4]}***")
                return {
                    'success': True,
                    'data': response.json() if response.text else {}
                }
            else:
                logger.error(f"[UAZAPI] Erro ao enviar: {response.status_code} - {response.text}")
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}"
                }
                
        except requests.exceptions.Timeout:
            logger.error("[UAZAPI] Timeout na requisição")
            return {
                'success': False,
                'error': 'Timeout na requisição'
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"[UAZAPI] Erro de conexão: {str(e)}")
            return {
                'success': False,
                'error': f'Erro de conexão: {str(e)}'
            }


# Instância global do cliente para uso simplificado
_client: Optional[UazapiClient] = None


def get_client() -> UazapiClient:
    """Retorna a instância global do cliente."""
    global _client
    if _client is None:
        _client = UazapiClient()
    return _client


def send_text(numero: str, mensagem: str) -> Dict[str, Any]:
    """
    Função de conveniência para enviar mensagem de texto.
    
    Args:
        numero: Número de telefone
        mensagem: Texto da mensagem
    
    Returns:
        Resposta da API
    """
    return get_client().send_text(numero, mensagem)


if __name__ == '__main__':
    # Teste básico do cliente
    print("Testando conexão com uazapi.dev...")
    client = UazapiClient()
    print(f"Base URL: {client.base_url}")
    print(f"API Key configurada: {'Sim' if client.api_key else 'Não'}")
    print(f"Instance ID configurado: {'Sim' if client.instance_id else 'Não'}")
