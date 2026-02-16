# DELTAHASH AUTO NODE MINING

This describes the automated mining bot for **DeltaHash**, supporting multiple accounts simultaneously with auto-reconnection and status monitoring.

## 🚀 Features

- **Multi-Account Support**: Run multiple accounts in parallel.
- **Auto Mining**: Automatically sends heartbeats to keep the mining session active.
- **Auto Reconnect**: Automatically reconnects if the session is disconnected.
- **Real-time Monitoring**: Displays mining speed, balance, and network epoch status.
- **Threaded Execution**: Each account runs in its own thread for optimal performance.

## 🛠️ Prerequisites

- Python 3.x
- Internet connection

## 📦 Installation

1. **Install Python**: Ensure Python is installed on your system.
2. **Install Dependencies**:
   ```bash
   pip install requests
   ```

## ⚙️ Configuration

Create a `config.json` file in the same directory as `bot.py`. Use the following format:

```json
{
  "accounts": [
    {
      "name": "Account 1",
      "connect_sid": "s%3Ayour_connect_sid_here_1"
    },
    {
      "name": "Account 2",
      "connect_sid": "s%3Ayour_connect_sid_here_2"
    }
  ]
}
```

### How to get `connect.sid`:
1. Login to [DeltaHash Portal](https://portal.deltahash.ai).
2. Open Developer Tools (**F12** or **Right Click > Inspect**).
3. Go to the **Application** tab.
4. Expand **Cookies** and select `https://portal.deltahash.ai`.
5. Copy the value of `connect.sid`.

## ▶️ Usage

Run the bot using the following command:

```bash
python bot.py
```

## ⚠️ Note
- The script uses `threading` to handle multiple accounts.
- Ensure your `connect.sid` is valid. If it expires, you may need to update it in `config.json`.
