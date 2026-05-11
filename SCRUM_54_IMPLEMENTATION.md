# SCRUM-54: Handshake Command Implementation

## Overview
This document describes the implementation of the client-side handshake message mechanism (SCRUM-54) for the IoT Device Simulator.

## Changes Made

### 1. New Command Framework (`commands.py`)
Created a command class architecture to support extensible command types:

- **`Command` (abstract base class)**: Defines the interface for all WebSocket commands
  - `get_payload()`: Returns the JSON payload to send
  - `get_name()`: Returns the command name
  - `send(send_func)`: Sends the command via the provided function

- **`Handshake` (command class)**: Implements the handshake mechanism
  - Auto-triggered after WebSocket connection
  - Supports dynamic configuration fields: `clientId`, `token`, `protocolVersion`
  - Includes input validation
  - Provides field update functionality

#### Handshake Payload Schema
```json
{
  "action": "handshake",
  "clientId": "client-identifier",
  "token": "authentication-token",
  "protocolVersion": "1.0"
}
```

### 2. WebSocket Client Enhancement (`ws_client.py`)
Updated `WebSocketManager` to support handshake:

- Added `handshake_config` parameter to constructor
- Accepts configuration dictionary with `clientId`, `token`, and `protocolVersion`
- Auto-triggers `Handshake` command in `_on_open()` callback
- Error handling for failed handshake validation
- Handshake payload is logged with other WebSocket messages

#### Configuration Example
```python
handshake_config = {
    "clientId": "device-001",
    "token": "secret-token",
    "protocolVersion": "1.0",
}
ws_manager = WebSocketManager(
    logger=logger,
    on_message=on_message,
    handshake_config=handshake_config
)
```

### 3. Updated Default Commands (`utilities.py`, `default_commands.json`)
Added `Handshake` as the first command in the DEFAULT_COMMANDS list:

```python
{
    "name": "Handshake",
    "payload": {
        "action": "handshake",
        "clientId": "default-client",
        "token": "",
        "protocolVersion": "1.0",
    },
}
```

### 4. UI Integration (`ui.py`)
Updated the application UI to pass handshake configuration to WebSocketManager:

```python
handshake_config = {
    "clientId": "tkinter-client-001",
    "token": "demo-token",
    "protocolVersion": "1.0",
}
self.ws_manager = WebSocketManager(
    logger=self.logger,
    on_message=self._handle_ws_message,
    on_status_change=self._handle_ws_status_change,
    handshake_config=handshake_config,
)
```

### 5. Test Coverage
Comprehensive unit and integration tests ensure reliability:

#### Unit Tests (`test_commands.py`)
- 10 tests covering Handshake command functionality
- Tests for initialization, validation, payload generation, field updates
- All tests pass ✓

#### Integration Tests (`test_ws_handshake.py`)
- 5 tests for WebSocketManager + Handshake integration
- Tests for auto-trigger on connection, payload structure, error handling
- All tests pass ✓

**Total: 15 passing tests**

## Features

### ✓ Implemented Features
1. **Handshake Command Class**: Extensible command framework following existing patterns
2. **Auto-Trigger**: Handshake sent immediately after WebSocket connection success
3. **Dynamic Configuration**: Fields (clientId, token, protocolVersion) configurable per connection
4. **Input Validation**: Validates all handshake fields with descriptive error messages
5. **Logging**: Both outbound handshake and server responses logged in UI
6. **Default Commands**: Handshake added to DEFAULT_COMMANDS list
7. **Error Handling**: Graceful error handling with logging for validation failures
8. **No Breaking Changes**: All existing APIs and commands remain functional

## Message Flow

```
1. User clicks "Connect"
   ↓
2. WebSocketManager.connect() initiates connection
   ↓
3. Server accepts WebSocket connection
   ↓
4. _on_open() callback triggered
   ↓
5. Handshake command instantiated with config
   ↓
6. Handshake.send() logs outbound message
   ↓
7. Handshake payload sent to server via WebSocket
   ↓
8. Server receives handshake message
   ↓
9. Server response logged in UI
```

## Log Output Example

```
[2026-05-07 10:30:45] Connecting to WebSocket: ws://localhost:8765/ws
[2026-05-07 10:30:46] WebSocket connected.
[2026-05-07 10:30:46] Sending Handshake command: {"action": "handshake", "clientId": "tkinter-client-001", "token": "demo-token", "protocolVersion": "1.0"}
[2026-05-07 10:30:46] Sent WebSocket message: {"action": "handshake", "clientId": "tkinter-client-001", "token": "demo-token", "protocolVersion": "1.0"}
[2026-05-07 10:30:46] WebSocket received: {"message": "Command received", "command": "{\"action\": \"handshake\", ...}", "status": "ok"}
```

## Files Modified/Created

### Created
- `commands.py` - New command framework with Handshake class
- `test_commands.py` - Unit tests for Handshake command
- `test_ws_handshake.py` - Integration tests for WebSocket handshake

### Modified
- `ws_client.py` - Added handshake support to WebSocketManager
- `utilities.py` - Added Handshake to DEFAULT_COMMANDS
- `default_commands.json` - Added Handshake configuration
- `ui.py` - Updated to initialize WebSocketManager with handshake_config
- `requirements.txt` - Added pytest>=7.0.0 for testing

## Acceptance Criteria Met

✓ Auto-trigger on connection success (default behavior)
✓ Handshake fields: clientId, token, protocol version
✓ Follows existing command pattern (Subscribe, Ping)
✓ Graceful error handling with logging
✓ Handshake sent immediately after connection
✓ Input validation for handshake fields
✓ Response logged in UI
✓ No breaking changes to existing APIs
✓ Comprehensive test coverage (15 tests)
✓ Configuration via DEFAULT_COMMANDS

## Usage

### Basic Usage (Auto-triggered)
Simply connect to the WebSocket, and the handshake is sent automatically:

```python
ws_manager = WebSocketManager(logger)
ws_manager.connect("ws://localhost:8765/ws")
# Handshake automatically sent after connection established
```

### Custom Configuration
Pass custom handshake configuration:

```python
handshake_config = {
    "clientId": "my-device-id",
    "token": "my-auth-token",
    "protocolVersion": "2.0"
}
ws_manager = WebSocketManager(
    logger=logger,
    handshake_config=handshake_config
)
ws_manager.connect("ws://localhost:8765/ws")
```

### Manual Handshake (for testing)
```python
from commands import Handshake

handshake = Handshake(
    logger=logger,
    client_id="test-client",
    token="test-token"
)
handshake.send(ws_manager.send_json)
```

## Future Enhancements

1. **Configuration UI**: Add UI controls to modify handshake fields before connection
2. **Handshake Response Handler**: Parse and handle specific handshake responses
3. **Retry Logic**: Implement retry mechanism for failed handshakes
4. **Additional Commands**: Extend Command framework for other operations (Subscribe, etc.)
5. **Command Queue**: Implement command queue for reliable delivery
6. **Telemetry**: Add performance metrics for handshake timing

## Testing

Run all tests:
```bash
python -m pytest -v
```

Run specific test suite:
```bash
python -m pytest test_commands.py -v
python -m pytest test_ws_handshake.py -v
```

All 15 tests pass successfully.

## Notes

- The handshake mechanism is designed to be non-intrusive and backward-compatible
- The server (gw_server.py) currently treats the handshake as a regular command and echoes it back
- Future enhancements can add server-side handshake validation and response customization
- The command framework provides a foundation for adding more command types in the future
