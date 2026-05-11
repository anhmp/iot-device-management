"""
Command classes for WebSocket client.
Implements a base Command class and specific command types like Handshake.
"""

import json
from typing import Optional
from abc import ABC, abstractmethod


class Command(ABC):
    """Base class for WebSocket commands."""

    def __init__(self, logger) -> None:
        self.logger = logger

    @abstractmethod
    def get_payload(self) -> dict:
        """Return the JSON payload to send to the server."""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Return the command name."""
        pass

    def send(self, send_func) -> None:
        """Send this command using the provided send function."""
        payload = self.get_payload()
        self.logger.log(f'Sending {self.get_name()} command: {json.dumps(payload)}')
        send_func(payload)


class Handshake(Command):
    """
    Handshake command sent immediately after WebSocket connection.
    Supports dynamic fields: clientId, token, protocol version.
    """

    def __init__(
        self,
        logger,
        client_id: str = "default-client",
        token: str = "",
        protocol_version: str = "1.0",
    ) -> None:
        super().__init__(logger)
        self.client_id = client_id
        self.token = token
        self.protocol_version = protocol_version
        self._validate()

    def _validate(self) -> None:
        """Validate handshake fields."""
        if not isinstance(self.client_id, str) or not self.client_id.strip():
            raise ValueError("clientId must be a non-empty string")
        if not isinstance(self.token, str):
            raise ValueError("token must be a string")
        if not isinstance(self.protocol_version, str) or not self.protocol_version.strip():
            raise ValueError("protocol_version must be a non-empty string")

    def get_name(self) -> str:
        """Return the command name."""
        return "Handshake"

    def get_payload(self) -> dict:
        """Return the JSON payload for handshake."""
        return {
            "action": "handshake",
            "clientId": self.client_id,
            "token": self.token,
            "protocolVersion": self.protocol_version,
        }

    def update_fields(
        self,
        client_id: Optional[str] = None,
        token: Optional[str] = None,
        protocol_version: Optional[str] = None,
    ) -> None:
        """Update handshake fields dynamically."""
        if client_id is not None:
            self.client_id = client_id
        if token is not None:
            self.token = token
        if protocol_version is not None:
            self.protocol_version = protocol_version
        self._validate()
