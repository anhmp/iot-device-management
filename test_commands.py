"""
Unit tests for the Handshake command implementation (SCRUM-54).
Tests validation, payload generation, and command sending.
"""

import pytest
import json
from unittest.mock import Mock
from commands import Handshake, Command


class TestHandshake:
    """Test suite for Handshake command."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_send_func = Mock()

    def test_handshake_initialization_default(self):
        """Test Handshake initialization with default values."""
        handshake = Handshake(self.mock_logger)
        assert handshake.client_id == "default-client"
        assert handshake.token == ""
        assert handshake.protocol_version == "1.0"

    def test_handshake_initialization_custom(self):
        """Test Handshake initialization with custom values."""
        handshake = Handshake(
            self.mock_logger,
            client_id="custom-client",
            token="test-token",
            protocol_version="2.0",
        )
        assert handshake.client_id == "custom-client"
        assert handshake.token == "test-token"
        assert handshake.protocol_version == "2.0"

    def test_handshake_validation_invalid_client_id(self):
        """Test that invalid clientId raises ValueError."""
        with pytest.raises(ValueError, match="clientId must be a non-empty string"):
            Handshake(self.mock_logger, client_id="")

    def test_handshake_validation_invalid_protocol_version(self):
        """Test that invalid protocol_version raises ValueError."""
        with pytest.raises(ValueError, match="protocol_version must be a non-empty string"):
            Handshake(self.mock_logger, protocol_version="")

    def test_handshake_get_name(self):
        """Test get_name returns correct command name."""
        handshake = Handshake(self.mock_logger)
        assert handshake.get_name() == "Handshake"

    def test_handshake_get_payload(self):
        """Test get_payload returns correctly formatted JSON."""
        handshake = Handshake(
            self.mock_logger,
            client_id="test-client",
            token="test-token",
            protocol_version="1.5",
        )
        payload = handshake.get_payload()
        
        assert payload["action"] == "handshake"
        assert payload["clientId"] == "test-client"
        assert payload["token"] == "test-token"
        assert payload["protocolVersion"] == "1.5"

    def test_handshake_send(self):
        """Test send method calls logger and send function."""
        handshake = Handshake(
            self.mock_logger,
            client_id="test-client",
            token="test-token",
        )
        handshake.send(self.mock_send_func)
        
        # Verify logger was called
        assert self.mock_logger.log.called
        log_call = self.mock_logger.log.call_args[0][0]
        assert "Sending Handshake command" in log_call
        
        # Verify send function was called with correct payload
        assert self.mock_send_func.called
        sent_payload = self.mock_send_func.call_args[0][0]
        assert sent_payload["action"] == "handshake"
        assert sent_payload["clientId"] == "test-client"

    def test_handshake_update_fields(self):
        """Test dynamic field updates."""
        handshake = Handshake(self.mock_logger)
        handshake.update_fields(
            client_id="updated-client",
            token="new-token",
            protocol_version="2.0",
        )
        
        assert handshake.client_id == "updated-client"
        assert handshake.token == "new-token"
        assert handshake.protocol_version == "2.0"

    def test_handshake_update_fields_partial(self):
        """Test partial field updates."""
        handshake = Handshake(
            self.mock_logger,
            client_id="original-client",
            token="original-token",
            protocol_version="1.0",
        )
        handshake.update_fields(client_id="updated-client")
        
        assert handshake.client_id == "updated-client"
        assert handshake.token == "original-token"  # unchanged
        assert handshake.protocol_version == "1.0"  # unchanged

    def test_handshake_update_fields_validation(self):
        """Test that update_fields validates the changes."""
        handshake = Handshake(self.mock_logger)
        with pytest.raises(ValueError):
            handshake.update_fields(client_id="")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
