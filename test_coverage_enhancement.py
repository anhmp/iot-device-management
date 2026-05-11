"""
Enhanced test suite for Handshake command - Edge cases and error scenarios (SCRUM-54).
Additional tests to improve coverage and identify risks.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock, call
from commands import Handshake, Command
from ws_client import WebSocketManager


class TestHandshakeEdgeCases:
    """Edge case and validation tests for Handshake command."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_send_func = Mock()

    # ==================== Client ID Edge Cases ====================
    
    def test_handshake_client_id_whitespace_only(self):
        """Test that whitespace-only clientId is rejected."""
        with pytest.raises(ValueError, match="clientId must be a non-empty string"):
            Handshake(self.mock_logger, client_id="   ")

    def test_handshake_client_id_with_spaces(self):
        """Test that clientId with spaces is accepted but stored as-is."""
        handshake = Handshake(self.mock_logger, client_id="client with spaces")
        assert handshake.client_id == "client with spaces"

    def test_handshake_client_id_very_long(self):
        """Test that very long clientId is accepted."""
        long_id = "client-" + "x" * 1000
        handshake = Handshake(self.mock_logger, client_id=long_id)
        assert handshake.client_id == long_id

    def test_handshake_client_id_special_characters(self):
        """Test that clientId with special characters is accepted."""
        special_id = "client!@#$%^&*()_+-=[]{}|;:',.<>?/`~"
        handshake = Handshake(self.mock_logger, client_id=special_id)
        assert handshake.client_id == special_id

    def test_handshake_client_id_unicode(self):
        """Test that clientId with unicode characters is accepted."""
        unicode_id = "device-設備-устройство-🔌"
        handshake = Handshake(self.mock_logger, client_id=unicode_id)
        assert handshake.client_id == unicode_id

    def test_handshake_client_id_none(self):
        """Test that None clientId is rejected."""
        with pytest.raises(ValueError):
            Handshake(self.mock_logger, client_id=None)

    def test_handshake_client_id_numeric_string(self):
        """Test that numeric string clientId is accepted."""
        handshake = Handshake(self.mock_logger, client_id="123456789")
        assert handshake.client_id == "123456789"

    # ==================== Token Edge Cases ====================

    def test_handshake_token_very_long(self):
        """Test that very long token is accepted."""
        long_token = "token-" + "x" * 2000
        handshake = Handshake(self.mock_logger, token=long_token)
        assert handshake.token == long_token

    def test_handshake_token_special_characters(self):
        """Test that token with special characters is accepted."""
        special_token = "eye!@#$%^&*()_+-=[]{}|;:',.<>?/`~"
        handshake = Handshake(self.mock_logger, token=special_token)
        assert handshake.token == special_token

    def test_handshake_token_unicode(self):
        """Test that token with unicode characters is accepted."""
        unicode_token = "token-設備-устройство"
        handshake = Handshake(self.mock_logger, token=unicode_token)
        assert handshake.token == unicode_token

    def test_handshake_token_base64_like(self):
        """Test that base64-like token is accepted."""
        b64_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        handshake = Handshake(self.mock_logger, token=b64_token)
        assert handshake.token == b64_token

    def test_handshake_token_json_like(self):
        """Test that JSON-like token is accepted."""
        json_token = '{"sub": "device", "iat": 1516239022}'
        handshake = Handshake(self.mock_logger, token=json_token)
        assert handshake.token == json_token

    def test_handshake_token_none(self):
        """Test that None token is rejected."""
        with pytest.raises(ValueError):
            Handshake(self.mock_logger, token=None)

    def test_handshake_token_int_type_rejected(self):
        """Test that non-string token types are rejected."""
        with pytest.raises(ValueError, match="token must be a string"):
            Handshake(self.mock_logger, token=12345)

    # ==================== Protocol Version Edge Cases ====================

    def test_handshake_protocol_version_whitespace_only(self):
        """Test that whitespace-only protocol_version is rejected."""
        with pytest.raises(ValueError, match="protocol_version must be a non-empty string"):
            Handshake(self.mock_logger, protocol_version="   ")

    def test_handshake_protocol_version_varied_formats(self):
        """Test that various version formats are accepted."""
        versions = ["1.0", "2.0", "1.0.0", "1.0.0-beta", "v1.0", "2023-05-07", "1.0.0.0"]
        for version in versions:
            handshake = Handshake(self.mock_logger, protocol_version=version)
            assert handshake.protocol_version == version

    def test_handshake_protocol_version_numeric_only(self):
        """Test that numeric-only protocol_version is accepted."""
        handshake = Handshake(self.mock_logger, protocol_version="123")
        assert handshake.protocol_version == "123"

    def test_handshake_protocol_version_unicode(self):
        """Test that unicode protocol_version is accepted."""
        version = "v১.०"
        handshake = Handshake(self.mock_logger, protocol_version=version)
        assert handshake.protocol_version == version

    # ==================== Field Update Edge Cases ====================

    def test_handshake_update_token_to_empty(self):
        """Test updating token to empty string (should be allowed)."""
        handshake = Handshake(self.mock_logger, token="original-token")
        handshake.update_fields(token="")
        assert handshake.token == ""

    def test_handshake_update_protocol_version_to_empty(self):
        """Test updating protocol_version to empty string (should fail validation)."""
        handshake = Handshake(self.mock_logger, protocol_version="1.0")
        with pytest.raises(ValueError):
            handshake.update_fields(protocol_version="")

    def test_handshake_update_client_id_to_whitespace(self):
        """Test updating client_id to whitespace (should fail)."""
        handshake = Handshake(self.mock_logger, client_id="original")
        with pytest.raises(ValueError):
            handshake.update_fields(client_id="   ")

    def test_handshake_update_all_fields_to_valid_values(self):
        """Test updating all fields at once with valid values."""
        handshake = Handshake(
            self.mock_logger,
            client_id="original",
            token="old-token",
            protocol_version="1.0"
        )
        handshake.update_fields(
            client_id="updated",
            token="new-token",
            protocol_version="2.0"
        )
        assert handshake.client_id == "updated"
        assert handshake.token == "new-token"
        assert handshake.protocol_version == "2.0"

    def test_handshake_update_with_none_values_ignored(self):
        """Test that None values in update_fields are ignored."""
        handshake = Handshake(
            self.mock_logger,
            client_id="original",
            token="original-token",
            protocol_version="1.0"
        )
        handshake.update_fields(client_id="updated", token=None, protocol_version=None)
        assert handshake.client_id == "updated"
        assert handshake.token == "original-token"
        assert handshake.protocol_version == "1.0"

    # ==================== Payload & Serialization ====================

    def test_handshake_payload_json_serializable(self):
        """Test that payload can be serialized to JSON."""
        handshake = Handshake(
            self.mock_logger,
            client_id="test-client",
            token="test-token",
            protocol_version="1.0"
        )
        payload = handshake.get_payload()
        json_str = json.dumps(payload)
        assert isinstance(json_str, str)
        deserialized = json.loads(json_str)
        assert deserialized == payload

    def test_handshake_payload_with_special_json_characters(self):
        """Test payload serialization with special JSON characters."""
        handshake = Handshake(
            self.mock_logger,
            client_id='test"client\'name',
            token='token\nwith\nnewlines\tand\ttabs',
            protocol_version='1.0'
        )
        payload = handshake.get_payload()
        json_str = json.dumps(payload)
        deserialized = json.loads(json_str)
        assert deserialized["clientId"] == handshake.client_id
        assert deserialized["token"] == handshake.token

    def test_handshake_payload_immutable_after_creation(self):
        """Test that modifying returned payload doesn't affect handshake state."""
        handshake = Handshake(
            self.mock_logger,
            client_id="original-client",
            token="original-token"
        )
        payload1 = handshake.get_payload()
        payload1["clientId"] = "modified-client"
        payload2 = handshake.get_payload()
        assert payload2["clientId"] == "original-client"

    # ==================== Send & Logging ====================

    def test_handshake_send_logs_correct_format(self):
        """Test that send logs the message in expected format."""
        handshake = Handshake(
            self.mock_logger,
            client_id="test-client",
            token="test-token"
        )
        handshake.send(self.mock_send_func)
        
        log_call = self.mock_logger.log.call_args[0][0]
        assert "Sending Handshake command:" in log_call
        assert "test-client" in log_call
        assert "test-token" in log_call

    def test_handshake_send_calls_send_func_with_payload(self):
        """Test that send calls the provided function with correct payload."""
        handshake = Handshake(self.mock_logger, client_id="test")
        handshake.send(self.mock_send_func)
        
        assert self.mock_send_func.call_count == 1
        sent_payload = self.mock_send_func.call_args[0][0]
        assert sent_payload["action"] == "handshake"

    def test_handshake_send_with_exception_in_send_func(self):
        """Test behavior when send_func raises an exception."""
        handshake = Handshake(self.mock_logger, client_id="test")
        failing_send = Mock(side_effect=RuntimeError("Send failed"))
        
        # Should raise the exception from send_func
        with pytest.raises(RuntimeError):
            handshake.send(failing_send)

    def test_handshake_send_empty_token_included(self):
        """Test that empty token is included in payload."""
        handshake = Handshake(self.mock_logger, client_id="test", token="")
        payload = handshake.get_payload()
        assert "token" in payload
        assert payload["token"] == ""

    # ==================== Type Validation ====================

    def test_handshake_client_id_type_int_rejected(self):
        """Test that non-string client_id types are rejected."""
        with pytest.raises(ValueError):
            Handshake(self.mock_logger, client_id=12345)

    def test_handshake_client_id_type_dict_rejected(self):
        """Test that dict client_id is rejected."""
        with pytest.raises(ValueError):
            Handshake(self.mock_logger, client_id={"id": "test"})

    def test_handshake_protocol_version_type_int_rejected(self):
        """Test that non-string protocol_version types are rejected."""
        with pytest.raises(ValueError):
            Handshake(self.mock_logger, protocol_version=1.0)


class TestWebSocketHandshakeIntegrationAdvanced:
    """Advanced integration tests for WebSocket + Handshake."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_on_message = Mock()
        self.mock_on_status_change = Mock()

    @patch('ws_client.WebSocketApp')
    def test_handshake_not_sent_when_config_invalid(self, mock_ws_app_class):
        """Test that handshake error is caught and logged when config is invalid."""
        mock_ws_app = MagicMock()
        mock_ws_app_class.return_value = mock_ws_app
        
        # Create WebSocketManager with invalid config
        ws_manager = WebSocketManager(
            self.mock_logger,
            handshake_config={"clientId": None, "token": "", "protocolVersion": "1.0"},
        )
        ws_manager.ws_app = mock_ws_app
        
        # Trigger _on_open
        ws_manager._on_open(mock_ws_app)
        
        # Error should be logged
        logger_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]
        assert any("Handshake error" in msg for msg in logger_calls)
        # send_json should not be called
        assert not mock_ws_app.send.called

    def test_ws_manager_handshake_config_isolation(self):
        """Test that handshake configs don't interfere between managers."""
        config1 = {
            "clientId": "client-1",
            "token": "token-1",
            "protocolVersion": "1.0"
        }
        config2 = {
            "clientId": "client-2",
            "token": "token-2",
            "protocolVersion": "2.0"
        }
        
        ws_manager1 = WebSocketManager(self.mock_logger, handshake_config=config1)
        ws_manager2 = WebSocketManager(self.mock_logger, handshake_config=config2)
        
        assert ws_manager1.handshake_config["clientId"] == "client-1"
        assert ws_manager2.handshake_config["clientId"] == "client-2"
        
        # Modifying one shouldn't affect the other
        ws_manager1.handshake_config["clientId"] = "modified"
        assert ws_manager2.handshake_config["clientId"] == "client-2"

    @patch('ws_client.WebSocketApp')
    def test_handshake_sent_with_all_config_fields(self, mock_ws_app_class):
        """Test that all handshake config fields are used in payload."""
        mock_ws_app = MagicMock()
        mock_ws_app_class.return_value = mock_ws_app
        
        config = {
            "clientId": "special-client-🔌",
            "token": "complex-token!@#$%^&*()",
            "protocolVersion": "2.5.1"
        }
        
        ws_manager = WebSocketManager(self.mock_logger, handshake_config=config)
        ws_manager.ws_app = mock_ws_app
        ws_manager._on_open(mock_ws_app)
        
        # Verify the send was called
        assert mock_ws_app.send.called
        sent_json = mock_ws_app.send.call_args[0][0]
        sent_payload = json.loads(sent_json)
        
        assert sent_payload["clientId"] == "special-client-🔌"
        assert sent_payload["token"] == "complex-token!@#$%^&*()"
        assert sent_payload["protocolVersion"] == "2.5.1"

    def test_ws_manager_preserves_handshake_config_reference(self):
        """Test that WebSocketManager stores the exact config provided."""
        config = {
            "clientId": "test-client",
            "token": "test-token",
            "protocolVersion": "1.0"
        }
        
        ws_manager = WebSocketManager(self.mock_logger, handshake_config=config)
        
        # Should reference the same dict or equivalent
        assert ws_manager.handshake_config == config


class TestCommandBaseClass:
    """Tests for Command abstract base class."""

    def test_command_is_abstract(self):
        """Test that Command cannot be instantiated directly."""
        mock_logger = Mock()
        with pytest.raises(TypeError):
            Command(mock_logger)

    def test_command_requires_subclass_implementation(self):
        """Test that Command requires get_payload and get_name implementation."""
        mock_logger = Mock()
        
        class IncompleteCommand(Command):
            def get_payload(self):
                return {}
            # Missing get_name implementation
        
        with pytest.raises(TypeError):
            IncompleteCommand(mock_logger)

    def test_handshake_is_command_subclass(self):
        """Test that Handshake is properly a Command subclass."""
        mock_logger = Mock()
        handshake = Handshake(mock_logger)
        assert isinstance(handshake, Command)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
