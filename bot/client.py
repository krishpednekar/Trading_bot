"""
Binance Futures Testnet client wrapper.

Loads API credentials from the .env file and constructs an authenticated
python-binance Client pointed at the USDT-M Futures Testnet.
"""

import os
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.logging_config import get_logger

logger = get_logger(__name__)

# Testnet base URLs (USDT-M Futures)
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com/fapi"
FUTURES_TESTNET_WS_URL = "wss://stream.binancefuture.com"


class BinanceFuturesClient:
    """
    Thin wrapper around python-binance Client configured for
    Binance USDT-M Futures Testnet.

    Usage:
        client = BinanceFuturesClient()
        raw_client = client.get_client()
    """

    def __init__(self, env_path: str = ".env") -> None:
        """
        Initialise client by loading .env credentials.

        Args:
            env_path: Path to the .env file (default: .env in CWD).

        Raises:
            EnvironmentError: If API_KEY or API_SECRET are missing.
            BinanceAPIException: On authentication failure.
            BinanceRequestException: On network / request failure.
        """
        load_dotenv(env_path)

        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

        if not api_key or not api_secret:
            msg = (
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set in the .env file. "
                "Generate testnet keys at https://testnet.binancefuture.com"
            )
            logger.error(msg)
            raise EnvironmentError(msg)

        logger.info("Initialising Binance Futures Testnet client.")

        try:
            self._client = Client(
                api_key=api_key,
                api_secret=api_secret,
                testnet=True,  # points SDK to testnet endpoints
            )

            # Override the futures base URL explicitly for USDT-M testnet
            self._client.FUTURES_URL = FUTURES_TESTNET_URL

            logger.info(
                "Binance Futures Testnet client initialised. Base URL: %s",
                FUTURES_TESTNET_URL,
            )

        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to initialise Binance client: %s", exc)
            raise

    def get_client(self) -> Client:
        """
        Return the underlying python-binance Client instance.

        Returns:
            Authenticated binance.client.Client.
        """
        return self._client

    def ping(self) -> bool:
        """
        Test connectivity to the Binance Futures Testnet.

        Returns:
            True if ping succeeds, False otherwise.
        """
        try:
            self._client.futures_ping()
            logger.info("Ping to Binance Futures Testnet successful.")
            return True
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Ping failed: %s", exc)
            return False