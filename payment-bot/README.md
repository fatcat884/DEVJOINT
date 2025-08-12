
# DEVJOINT Solana Payment Monitoring Bot

A professional-grade payment monitoring system for Solana blockchain transactions, designed to automatically detect and confirm payments to your wallet addresses.

## Features

- **Real-time Monitoring**: Continuous monitoring of Solana blockchain transactions
- **Multi-token Support**: Supports SOL, USDT, USDC, USDE, and other SPL tokens
- **Automatic Confirmation**: Automatically confirms payments and updates user balances
- **Robust Error Handling**: Professional error handling with retry mechanisms
- **Database Integration**: SQLite database for payment tracking and history
- **Webhook Notifications**: Real-time notifications to your web application
- **Graceful Shutdown**: Proper cleanup on system shutdown
- **Health Monitoring**: Built-in health checks and logging

## Prerequisites

- Python 3.8+
- Solana RPC endpoint (Mainnet or Devnet)
- Target wallet address for monitoring

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy environment configuration:
```bash
cp .env.example .env
```

3. Configure your environment variables in `.env`:
```env
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
WALLET_ADDRESS=YOUR_SOLANA_WALLET_ADDRESS
WEBHOOK_URL=http://localhost:8080/api/payment/webhook
```

## Usage

### Running the Bot

```bash
python run_bot.py
```

### Configuration Options

- `SOLANA_RPC_URL`: Solana RPC endpoint
- `WALLET_ADDRESS`: Your wallet address to monitor
- `POLL_INTERVAL`: How often to check for new transactions (seconds)
- `REQUIRED_CONFIRMATIONS`: Number of block confirmations required
- `PAYMENT_TIMEOUT_MINUTES`: Payment expiration time
- `WEBHOOK_URL`: URL to notify when payments are confirmed

### Supported Tokens

- SOL (Native Solana)
- USDT (Tether)
- USDC (USD Coin)
- USDE (Ethena USDe)

## Architecture

The bot consists of several key components:

1. **SolanaPaymentMonitor**: Main monitoring class
2. **DatabaseManager**: Handles payment storage and retrieval
3. **PaymentAPI**: API endpoints for payment management
4. **Config**: Configuration management

## Database Schema

The bot uses SQLite with the following tables:

- `payment_requests`: Stores payment requests and their status
- `transaction_history`: Stores transaction details and history

## API Integration

The bot provides webhook notifications to your web application when payments are confirmed:

```json
{
  "payment_id": "payment_123",
  "user_id": "user_456",
  "status": "confirmed",
  "transaction_hash": "5j7k8l9m...",
  "joints_amount": 600,
  "bonus_amount": 120,
  "confirmed_at": "2024-01-15T10:30:00Z"
}
```

## Monitoring and Logging

The bot provides comprehensive logging:

- Payment confirmations
- Transaction processing
- Error handling
- Health checks
- Performance metrics

Logs are written to both file and console for easy monitoring.

## Security Considerations

- Never store private keys in the bot
- Use secure RPC endpoints
- Implement proper API authentication
- Monitor bot performance and uptime
- Regular database backups

## Error Handling

The bot includes robust error handling:

- Automatic retry mechanisms
- Graceful degradation
- Proper exception logging
- Health monitoring
- Database connection pooling

## Development

To contribute to the bot:

1. Follow Python best practices
2. Add comprehensive tests
3. Update documentation
4. Use proper type hints
5. Follow the existing code style

## Support

For issues or questions:

1. Check the logs first
2. Verify your configuration
3. Ensure proper network connectivity
4. Contact the development team

## License

This software is proprietary to DEVJOINT and is not licensed for distribution.
