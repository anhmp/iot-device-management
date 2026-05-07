"""
Integration tests for Handshake with WebSocket client (SCRUM-54).
Tests auto-trigger on connection and message logging.
"""

import json
from unittest.mock import Mock, patch, MagicMock
import pytest
from commands import Handshake
from ws_client import WebSocketManager


class TestWebSocketManagerHandshake:
    """Test suite for WebSocketManager handshake integration."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_on_message = Mock()
        self.mock_on_status_change = Mock()

    def test_ws_manager_initialization_with_handshake_config(self):
        """Test WebSocketManager initializes with handshake config."""
        handshake_config = {
            "clientId": "test-client",
            "token": "test-token",
            "protocolVersion": "1.5",
        }
        ws_manager = WebSocketManager(
            self.mock_logger,
            on_message=self.mock_on_message,
            on_status_change=self.mock_on_status_change,
            handshake_config=handshake_config,
        )
        
        assert ws_manager.handshake_config == handshake_config

    def test_ws_manager_initialization_default_handshake(self):
        """Test WebSocketManager uses default handshake config if not provided."""
        ws_manager = WebSocketManager(self.mock_logger)
        
        assert ws_manager.handshake_config["clientId"] == "default-client"
        assert ws_manager.handshake_config["token"] == ""
        assert ws_manager.handshake_config["protocolVersion"] == "1.0"

    @patch('ws_client.WebSocketApp')
    def test_handshake_sent_on_connection(self, mock_ws_app_class):
        """Test that handshake is sent immediately after connection."""
        # Set up mock WebSocket app
        mock_ws_app = MagicMock()
        mock_ws_app_class.return_value = mock_ws_app
        
        handshake_config = {
            "clientId": "integration-test-client",
            "token": "integration-test-token",
            "protocolVersion": "1.0",
        }
        
        ws_manager = WebSocketManager(
            self.mock_logger,
            handshake_config=handshake_config,
        )
        
        # Set ws_app and mark as connected
        ws_manager.ws_app = mock_ws_app
        
        # Manually call _on_open to simulate connection
        ws_manager._on_open(mock_ws_app)
        
        # Verify status changed to connected
        assert ws_manager.connected is True
        
        # Verify logger messages
        logger_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]
        assert any("WebSocket connected" in msg for msg in logger_calls)
        assert any("Sending Handshake command" in msg for msg in logger_calls)
        
        # Verify send was called with handshake payload
        assert mock_ws_app.send.called

    def test_handshake_payload_structure(self):
        """Test that handshake payload has correct structure."""
        handshake_config = {
            "clientId": "test-client-123",
            "token": "secret-token-abc",
            "protocolVersion": "2.0",
        }
        
        ws_manager = WebSocketManager(
            self.mock_logger,
            handshake_config=handshake_config,
        )
        
        handshake = Handshake(
            self.mock_logger,
            client_id=handshake_config["clientId"],
            token=handshake_config["token"],
            protocol_version=handshake_config["protocolVersion"],
        )
        
        payload = handshake.get_payload()
        
        # Verify payload structure
        assert "action" in payload
        assert payload["action"] == "handshake"
        assert payload["clientId"] == "test-client-123"
        assert payload["token"] == "secret-token-abc"
        assert payload["protocolVersion"] == "2.0"

    def test_handshake_error_handling(self):
        """Test that handshake errors are properly logged."""
        # Create a mock logger that will track error messages
        mock_logger = Mock()
        
        ws_manager = WebSocketManager(
            mock_logger,
            handshake_config={"clientId": "", "token": "", "protocolVersion": "1.0"},
        )
        
        mock_ws_app = MagicMock()
        # Call _on_open which should catch the validation error
        ws_manager._on_open(mock_ws_app)
        
        # Verify error was logged
        logger_calls = [call[0][0] for call in mock_logger.log.call_args_list]
        assert any("Handshake error" in msg for msg in logger_calls)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
