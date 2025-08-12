
#!/usr/bin/env python3
"""
DEVJOINT Payment Bot Runner
Professional payment monitoring system starter
"""

import asyncio
import logging
import signal
import sys
from solana_payment_monitor import SolanaPaymentMonitor, SolanaConfig
from config import Config

# Setup logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class PaymentBotRunner:
    """Payment bot runner with graceful shutdown"""
    
    def __init__(self):
        self.monitor = None
        self.running = False
    
    async def start(self):
        """Start the payment bot"""
        try:
            # Validate configuration
            if not Config.WALLET_ADDRESS:
                logger.error("WALLET_ADDRESS is required in environment variables")
                return False
            
            # Create configuration
            config = SolanaConfig(
                rpc_url=Config.SOLANA_RPC_URL,
                wallet_address=Config.WALLET_ADDRESS,
                required_confirmations=Config.REQUIRED_CONFIRMATIONS,
                poll_interval=Config.POLL_INTERVAL
            )
            
            # Initialize monitor
            self.monitor = SolanaPaymentMonitor(config)
            
            # Setup signal handlers
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)
            
            logger.info("🚀 Starting DEVJOINT Payment Bot...")
            logger.info(f"📡 Monitoring wallet: {Config.WALLET_ADDRESS}")
            logger.info(f"🔄 Poll interval: {Config.POLL_INTERVAL} seconds")
            logger.info(f"✅ Required confirmations: {Config.REQUIRED_CONFIRMATIONS}")
            
            self.running = True
            
            # Start monitoring
            await self.monitor.start_monitoring()
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to start payment bot: {e}")
            return False
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
        self.running = False
        
        if self.monitor:
            asyncio.create_task(self.monitor.stop_monitoring())
    
    async def stop(self):
        """Stop the payment bot"""
        if self.monitor:
            await self.monitor.stop_monitoring()
        logger.info("✅ Payment bot stopped")

async def main():
    """Main entry point"""
    runner = PaymentBotRunner()
    
    try:
        success = await runner.start()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("🛑 Received KeyboardInterrupt")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        sys.exit(1)
    finally:
        await runner.stop()

if __name__ == "__main__":
    asyncio.run(main())
