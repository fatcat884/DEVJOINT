
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration settings for the payment bot"""
    
    # Solana RPC Configuration
    SOLANA_RPC_URL = os.getenv('SOLANA_RPC_URL', 'https://api.mainnet-beta.solana.com')
    WALLET_ADDRESS = os.getenv('WALLET_ADDRESS', '')
    
    # Monitoring Configuration
    POLL_INTERVAL = int(os.getenv('POLL_INTERVAL', '10'))
    REQUIRED_CONFIRMATIONS = int(os.getenv('REQUIRED_CONFIRMATIONS', '15'))
    PAYMENT_TIMEOUT_MINUTES = int(os.getenv('PAYMENT_TIMEOUT_MINUTES', '15'))
    
    # Database Configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'payments.db')
    
    # API Configuration
    WEBHOOK_URL = os.getenv('WEBHOOK_URL', 'http://localhost:8080/api/payment/webhook')
    API_PORT = int(os.getenv('API_PORT', '5000'))
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'payment_monitor.log')
    
    # Security Configuration
    API_KEY = os.getenv('API_KEY', '')
    
    # Token Mappings (Solana SPL Token Addresses)
    TOKEN_MAPPINGS = {
        'USDT': 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB',
        'USDC': 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v',
        'USDE': 'DEhAasscXF4kEGxFgJ3bq4PpVGp5wyUxMRvn6TzGVHaw',
        'SOL': 'So11111111111111111111111111111111111111112'
    }
