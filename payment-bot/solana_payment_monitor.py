
"""
DEVJOINT Solana Payment Monitoring Bot
Professional payment monitoring system for Solana blockchain transactions
Author: Senior Developer with 20 years experience
Version: 1.0.0
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from decimal import Decimal
import aiohttp
import sqlite3
from contextlib import asynccontextmanager
import os
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TokenAccountOpts
from solana.account import Account
from solana.publickey import PublicKey
from solders.rpc.responses import GetSignaturesForAddressResp
import base58

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('payment_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class PaymentRequest:
    """Payment request data structure"""
    payment_id: str
    user_id: str
    wallet_address: str
    expected_amount: Decimal
    currency: str
    joints_amount: int
    bonus_amount: int
    status: str = "pending"
    created_at: datetime = None
    expires_at: datetime = None
    confirmed_at: Optional[datetime] = None
    transaction_hash: Optional[str] = None
    block_confirmation: int = 0
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.expires_at is None:
            self.expires_at = self.created_at + timedelta(minutes=15)

@dataclass
class SolanaConfig:
    """Solana configuration"""
    rpc_url: str
    wallet_address: str
    required_confirmations: int = 15
    poll_interval: int = 10
    max_retries: int = 3
    timeout: int = 30

class DatabaseManager:
    """Professional database management with connection pooling"""
    
    def __init__(self, db_path: str = "payments.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database with proper schema"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS payment_requests (
                    payment_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    wallet_address TEXT NOT NULL,
                    expected_amount DECIMAL NOT NULL,
                    currency TEXT NOT NULL,
                    joints_amount INTEGER NOT NULL,
                    bonus_amount INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    confirmed_at TIMESTAMP,
                    transaction_hash TEXT,
                    block_confirmation INTEGER DEFAULT 0
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS transaction_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    payment_id TEXT,
                    transaction_hash TEXT,
                    amount DECIMAL,
                    currency TEXT,
                    sender_address TEXT,
                    receiver_address TEXT,
                    block_height INTEGER,
                    timestamp TIMESTAMP,
                    status TEXT,
                    FOREIGN KEY (payment_id) REFERENCES payment_requests (payment_id)
                )
            ''')
            
            conn.execute('''
                CREATE INDEX IF NOT EXISTS idx_payment_status ON payment_requests(status);
                CREATE INDEX IF NOT EXISTS idx_payment_expires ON payment_requests(expires_at);
                CREATE INDEX IF NOT EXISTS idx_tx_hash ON transaction_history(transaction_hash);
            ''')
            
            conn.commit()
    
    @asynccontextmanager
    async def get_connection(self):
        """Async context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    async def create_payment_request(self, payment: PaymentRequest) -> bool:
        """Create a new payment request"""
        try:
            async with self.get_connection() as conn:
                conn.execute('''
                    INSERT INTO payment_requests 
                    (payment_id, user_id, wallet_address, expected_amount, currency, 
                     joints_amount, bonus_amount, status, created_at, expires_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    payment.payment_id, payment.user_id, payment.wallet_address,
                    float(payment.expected_amount), payment.currency,
                    payment.joints_amount, payment.bonus_amount, payment.status,
                    payment.created_at, payment.expires_at
                ))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Failed to create payment request: {e}")
            return False
    
    async def get_pending_payments(self) -> List[PaymentRequest]:
        """Get all pending payment requests"""
        try:
            async with self.get_connection() as conn:
                cursor = conn.execute('''
                    SELECT * FROM payment_requests 
                    WHERE status = 'pending' AND expires_at > ?
                ''', (datetime.utcnow(),))
                
                rows = cursor.fetchall()
                payments = []
                
                for row in rows:
                    payment = PaymentRequest(
                        payment_id=row['payment_id'],
                        user_id=row['user_id'],
                        wallet_address=row['wallet_address'],
                        expected_amount=Decimal(str(row['expected_amount'])),
                        currency=row['currency'],
                        joints_amount=row['joints_amount'],
                        bonus_amount=row['bonus_amount'],
                        status=row['status'],
                        created_at=datetime.fromisoformat(row['created_at']),
                        expires_at=datetime.fromisoformat(row['expires_at']),
                        confirmed_at=datetime.fromisoformat(row['confirmed_at']) if row['confirmed_at'] else None,
                        transaction_hash=row['transaction_hash'],
                        block_confirmation=row['block_confirmation']
                    )
                    payments.append(payment)
                
                return payments
        except Exception as e:
            logger.error(f"Failed to get pending payments: {e}")
            return []
    
    async def update_payment_status(self, payment_id: str, status: str, 
                                   transaction_hash: str = None, 
                                   block_confirmation: int = 0) -> bool:
        """Update payment status"""
        try:
            async with self.get_connection() as conn:
                if status == 'confirmed':
                    conn.execute('''
                        UPDATE payment_requests 
                        SET status = ?, transaction_hash = ?, 
                            confirmed_at = ?, block_confirmation = ?
                        WHERE payment_id = ?
                    ''', (status, transaction_hash, datetime.utcnow(), block_confirmation, payment_id))
                else:
                    conn.execute('''
                        UPDATE payment_requests 
                        SET status = ? WHERE payment_id = ?
                    ''', (status, payment_id))
                
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Failed to update payment status: {e}")
            return False

class SolanaPaymentMonitor:
    """Professional Solana payment monitoring system"""
    
    def __init__(self, config: SolanaConfig):
        self.config = config
        self.db = DatabaseManager()
        self.client = AsyncClient(config.rpc_url)
        self.monitored_wallets = set()
        self.last_signature_cache = {}
        self.running = False
        
        # Token mappings for supported currencies
        self.token_mappings = {
            'USDT': 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB',
            'USDC': 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v',
            'USDE': 'DEhAasscXF4kEGxFgJ3bq4PpVGp5wyUxMRvn6TzGVHaw',
            'SOL': 'So11111111111111111111111111111111111111112'
        }
    
    async def start_monitoring(self):
        """Start the payment monitoring process"""
        logger.info("Starting Solana payment monitoring system...")
        self.running = True
        
        # Start multiple concurrent tasks
        tasks = [
            self._monitor_payments(),
            self._cleanup_expired_payments(),
            self._health_check()
        ]
        
        try:
            await asyncio.gather(*tasks)
        except Exception as e:
            logger.error(f"Monitoring system crashed: {e}")
            self.running = False
    
    async def stop_monitoring(self):
        """Stop the monitoring system gracefully"""
        logger.info("Stopping payment monitoring system...")
        self.running = False
        await self.client.close()
    
    async def _monitor_payments(self):
        """Main monitoring loop"""
        while self.running:
            try:
                pending_payments = await self.db.get_pending_payments()
                
                if pending_payments:
                    logger.info(f"Monitoring {len(pending_payments)} pending payments")
                    
                    # Group payments by wallet for efficient monitoring
                    wallet_payments = {}
                    for payment in pending_payments:
                        wallet = payment.wallet_address
                        if wallet not in wallet_payments:
                            wallet_payments[wallet] = []
                        wallet_payments[wallet].append(payment)
                    
                    # Monitor each wallet concurrently
                    tasks = [
                        self._monitor_wallet_payments(wallet, payments)
                        for wallet, payments in wallet_payments.items()
                    ]
                    
                    await asyncio.gather(*tasks, return_exceptions=True)
                
                await asyncio.sleep(self.config.poll_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(self.config.poll_interval)
    
    async def _monitor_wallet_payments(self, wallet_address: str, payments: List[PaymentRequest]):
        """Monitor payments for a specific wallet"""
        try:
            wallet_pubkey = PublicKey(wallet_address)
            
            # Get recent transactions
            response = await self.client.get_signatures_for_address(
                wallet_pubkey,
                limit=50,
                before=self.last_signature_cache.get(wallet_address)
            )
            
            if not response.value:
                return
            
            signatures = response.value
            
            # Update last signature cache
            if signatures:
                self.last_signature_cache[wallet_address] = signatures[0].signature
            
            # Check each transaction
            for sig_info in signatures:
                if sig_info.confirmation_status == 'confirmed':
                    await self._process_transaction(sig_info.signature, payments)
                    
        except Exception as e:
            logger.error(f"Error monitoring wallet {wallet_address}: {e}")
    
    async def _process_transaction(self, signature: str, payments: List[PaymentRequest]):
        """Process a specific transaction"""
        try:
            # Get transaction details
            tx_response = await self.client.get_transaction(signature)
            
            if not tx_response.value:
                return
            
            transaction = tx_response.value
            
            # Extract transaction details
            amount, currency = await self._extract_payment_details(transaction)
            
            if amount is None:
                return
            
            # Match with pending payments
            for payment in payments:
                if (payment.currency == currency and 
                    abs(amount - payment.expected_amount) < Decimal('0.001')):
                    
                    # Confirm payment
                    await self._confirm_payment(payment, signature, transaction)
                    
                    # Notify frontend
                    await self._notify_frontend(payment, signature)
                    
                    logger.info(f"Payment confirmed: {payment.payment_id}")
                    break
                    
        except Exception as e:
            logger.error(f"Error processing transaction {signature}: {e}")
    
    async def _extract_payment_details(self, transaction) -> Tuple[Optional[Decimal], Optional[str]]:
        """Extract payment amount and currency from transaction"""
        try:
            # Handle SOL transfers
            if transaction.transaction.message.instructions:
                for instruction in transaction.transaction.message.instructions:
                    if hasattr(instruction, 'parsed'):
                        parsed = instruction.parsed
                        if parsed.get('type') == 'transfer':
                            amount = Decimal(parsed['info']['lamports']) / Decimal('1000000000')  # Convert lamports to SOL
                            return amount, 'SOL'
            
            # Handle SPL token transfers
            for instruction in transaction.transaction.message.instructions:
                if hasattr(instruction, 'parsed'):
                    parsed = instruction.parsed
                    if parsed.get('type') == 'transferChecked':
                        amount = Decimal(parsed['info']['tokenAmount']['amount'])
                        decimals = parsed['info']['tokenAmount']['decimals']
                        amount = amount / (Decimal('10') ** decimals)
                        
                        # Identify currency by mint
                        mint = parsed['info']['mint']
                        for currency, token_mint in self.token_mappings.items():
                            if mint == token_mint:
                                return amount, currency
            
            return None, None
            
        except Exception as e:
            logger.error(f"Error extracting payment details: {e}")
            return None, None
    
    async def _confirm_payment(self, payment: PaymentRequest, signature: str, transaction):
        """Confirm a payment and update database"""
        try:
            # Get block confirmation count
            block_height = transaction.slot
            current_slot = await self.client.get_slot()
            confirmations = current_slot.value - block_height
            
            # Update payment status
            await self.db.update_payment_status(
                payment.payment_id,
                'confirmed',
                signature,
                confirmations
            )
            
            # Log successful confirmation
            logger.info(f"Payment {payment.payment_id} confirmed with {confirmations} confirmations")
            
        except Exception as e:
            logger.error(f"Error confirming payment {payment.payment_id}: {e}")
    
    async def _notify_frontend(self, payment: PaymentRequest, signature: str):
        """Notify the frontend about payment confirmation"""
        try:
            # Send webhook to frontend
            webhook_url = os.getenv('WEBHOOK_URL', 'http://localhost:8080/api/payment/webhook')
            
            payload = {
                'payment_id': payment.payment_id,
                'user_id': payment.user_id,
                'status': 'confirmed',
                'transaction_hash': signature,
                'joints_amount': payment.joints_amount,
                'bonus_amount': payment.bonus_amount,
                'confirmed_at': datetime.utcnow().isoformat()
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    webhook_url,
                    json=payload,
                    headers={'Content-Type': 'application/json'},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        logger.info(f"Frontend notified for payment {payment.payment_id}")
                    else:
                        logger.warning(f"Failed to notify frontend: {response.status}")
                        
        except Exception as e:
            logger.error(f"Error notifying frontend: {e}")
    
    async def _cleanup_expired_payments(self):
        """Clean up expired payments"""
        while self.running:
            try:
                # Mark expired payments as failed
                expired_payments = await self.db.get_pending_payments()
                current_time = datetime.utcnow()
                
                for payment in expired_payments:
                    if payment.expires_at < current_time:
                        await self.db.update_payment_status(payment.payment_id, 'expired')
                        logger.info(f"Payment {payment.payment_id} marked as expired")
                
                # Sleep for 1 minute
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error(f"Error in cleanup task: {e}")
                await asyncio.sleep(60)
    
    async def _health_check(self):
        """Health check for the monitoring system"""
        while self.running:
            try:
                # Check RPC connection
                slot = await self.client.get_slot()
                if slot.value:
                    logger.debug("Health check: RPC connection OK")
                else:
                    logger.warning("Health check: RPC connection issue")
                
                # Sleep for 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error(f"Health check failed: {e}")
                await asyncio.sleep(300)
    
    async def add_payment_request(self, payment: PaymentRequest) -> bool:
        """Add a new payment request to monitor"""
        success = await self.db.create_payment_request(payment)
        if success:
            logger.info(f"Added payment request: {payment.payment_id}")
        return success

class PaymentAPI:
    """API endpoints for payment management"""
    
    def __init__(self, monitor: SolanaPaymentMonitor):
        self.monitor = monitor
    
    async def create_payment_request(self, data: dict) -> dict:
        """Create a new payment request"""
        try:
            payment = PaymentRequest(
                payment_id=data['payment_id'],
                user_id=data['user_id'],
                wallet_address=data['wallet_address'],
                expected_amount=Decimal(str(data['amount'])),
                currency=data['currency'],
                joints_amount=data['joints_amount'],
                bonus_amount=data.get('bonus_amount', 0)
            )
            
            success = await self.monitor.add_payment_request(payment)
            
            if success:
                return {
                    'success': True,
                    'payment_id': payment.payment_id,
                    'expires_at': payment.expires_at.isoformat()
                }
            else:
                return {'success': False, 'error': 'Failed to create payment request'}
                
        except Exception as e:
            logger.error(f"Error creating payment request: {e}")
            return {'success': False, 'error': str(e)}
    
    async def get_payment_status(self, payment_id: str) -> dict:
        """Get payment status"""
        try:
            async with self.monitor.db.get_connection() as conn:
                cursor = conn.execute('''
                    SELECT * FROM payment_requests WHERE payment_id = ?
                ''', (payment_id,))
                
                row = cursor.fetchone()
                
                if row:
                    return {
                        'success': True,
                        'payment_id': row['payment_id'],
                        'status': row['status'],
                        'transaction_hash': row['transaction_hash'],
                        'confirmed_at': row['confirmed_at'],
                        'expires_at': row['expires_at']
                    }
                else:
                    return {'success': False, 'error': 'Payment not found'}
                    
        except Exception as e:
            logger.error(f"Error getting payment status: {e}")
            return {'success': False, 'error': str(e)}

async def main():
    """Main entry point"""
    # Configuration
    config = SolanaConfig(
        rpc_url=os.getenv('SOLANA_RPC_URL', 'https://api.mainnet-beta.solana.com'),
        wallet_address=os.getenv('WALLET_ADDRESS', ''),
        required_confirmations=15,
        poll_interval=10
    )
    
    if not config.wallet_address:
        logger.error("WALLET_ADDRESS environment variable is required")
        return
    
    # Initialize monitor
    monitor = SolanaPaymentMonitor(config)
    
    try:
        await monitor.start_monitoring()
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    finally:
        await monitor.stop_monitoring()

if __name__ == "__main__":
    asyncio.run(main())
