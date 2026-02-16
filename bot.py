import requests
import json
import time
import random
import sys
import os
import threading
from datetime import datetime

# ============================================================
#  DELTAHASH AUTO NODE MINING - MULTI ACCOUNT
#  Script berjalan otomatis tanpa henti untuk banyak akun
# ============================================================

BASE_URL = "https://portal.deltahash.ai"

HEADERS = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9",
    "cache-control": "no-cache",
    "content-type": "application/json",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "sec-ch-ua": '"Not(A:Brand";v="8", "Chromium";v="144", "Microsoft Edge";v="144"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "referer": "https://portal.deltahash.ai/",
}

HEARTBEAT_INTERVAL = 60  # detik

# ====================== WARNA CONSOLE ======================
COLORS = [
    "\033[96m",  # Cyan
    "\033[93m",  # Yellow
    "\033[95m",  # Magenta
    "\033[92m",  # Green
    "\033[94m",  # Blue
    "\033[91m",  # Red
    "\033[97m",  # White
]

class Colors:
    RESET   = "\033[0m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"

# Thread lock untuk print
print_lock = threading.Lock()

def timestamp():
    return datetime.now().strftime("%H:%M:%S")

def log(tag, tag_color, icon, msg):
    with print_lock:
        print(f"  {Colors.DIM}[{timestamp()}]{Colors.RESET} {tag_color}[{tag}]{Colors.RESET} {icon}  {msg}")

def log_info(tag, tag_color, msg):
    log(tag, tag_color, f"{Colors.CYAN}ℹ{Colors.RESET}", msg)

def log_success(tag, tag_color, msg):
    log(tag, tag_color, f"{Colors.GREEN}✓{Colors.RESET}", msg)

def log_warning(tag, tag_color, msg):
    log(tag, tag_color, f"{Colors.YELLOW}⚠{Colors.RESET}", msg)

def log_error(tag, tag_color, msg):
    log(tag, tag_color, f"{Colors.RED}✗{Colors.RESET}", msg)

def log_mining(tag, tag_color, msg):
    log(tag, tag_color, f"{Colors.MAGENTA}⛏{Colors.RESET}", msg)

def print_banner():
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
    ╔══════════════════════════════════════════════╗
    ║     DELTAHASH AUTO NODE MINING               ║
    ║     ─────────────────────────                ║
    ║     https://t.me/MDFKOfficial                ║
    ╚══════════════════════════════════════════════╝
{Colors.RESET}"""
    with print_lock:
        print(banner)

def print_separator(tag="", tag_color=""):
    with print_lock:
        if tag:
            print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")
        else:
            print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")

# ====================== LOAD CONFIG ======================
def load_config():
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
        accounts = config.get("accounts", [])
        if not accounts:
            print(f"  {Colors.RED}✗  Tidak ada akun di config.json!{Colors.RESET}")
            sys.exit(1)
        return accounts
    except FileNotFoundError:
        print(f"  {Colors.RED}✗  config.json tidak ditemukan!{Colors.RESET}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"  {Colors.RED}✗  config.json format salah!{Colors.RESET}")
        sys.exit(1)

# ====================== API FUNCTIONS ======================
def create_session(connect_sid):
    session = requests.Session()
    session.headers.update(HEADERS)
    session.cookies.set("connect.sid", connect_sid, domain="portal.deltahash.ai")
    return session

def get_user_info(session, tag, tag_color):
    try:
        resp = session.get(f"{BASE_URL}/api/auth/me", timeout=30)
        if resp.status_code == 200:
            return resp.json()
        else:
            log_warning(tag, tag_color, f"Auth check status: {resp.status_code}")
            return None
    except Exception as e:
        log_error(tag, tag_color, f"Auth check error: {e}")
        return None

def connect_mining(session, tag, tag_color):
    try:
        resp = session.post(f"{BASE_URL}/api/mining/connect", json={}, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                sess = data.get("session", {})
                epoch = data.get("epochNumber", "?")
                log_success(tag, tag_color, f"Mining connected! Epoch: {Colors.YELLOW}#{epoch}{Colors.RESET}")
                log_info(tag, tag_color, f"Session ID: {Colors.WHITE}{sess.get('id', '?')}{Colors.RESET} | Device: {Colors.WHITE}{sess.get('deviceId', '?')}{Colors.RESET}")
                return True
            else:
                log_error(tag, tag_color, f"Connect failed: {data}")
                return False
        else:
            log_error(tag, tag_color, f"Connect HTTP {resp.status_code}: {resp.text[:200]}")
            return False
    except Exception as e:
        log_error(tag, tag_color, f"Connect error: {e}")
        return False

def check_status(session, tag, tag_color):
    try:
        resp = session.get(f"{BASE_URL}/api/mining/status", timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            balance = data.get("balance", 0)
            speed = data.get("miningSpeed", 0)
            multiplier = data.get("multiplier", 0)
            is_mining = data.get("isMining", False)
            active_miners = data.get("activeMiners", 0)
            epoch = data.get("epoch", {})
            epoch_num = epoch.get("number", "?")

            mining_status = f"{Colors.GREEN}ACTIVE{Colors.RESET}" if is_mining else f"{Colors.RED}INACTIVE{Colors.RESET}"

            print_separator()
            log_mining(tag, tag_color, f"Status: {mining_status}")
            log_mining(tag, tag_color, f"Balance: {Colors.YELLOW}{Colors.BOLD}{balance:.6f}{Colors.RESET} $DELTA")
            log_mining(tag, tag_color, f"Speed: {Colors.CYAN}{speed}{Colors.RESET}/s | Multiplier: {Colors.CYAN}{multiplier}x{Colors.RESET}")
            log_mining(tag, tag_color, f"Epoch: {Colors.WHITE}#{epoch_num}{Colors.RESET} | Miners: {Colors.WHITE}{active_miners}{Colors.RESET}")
            print_separator()

            return data
        else:
            log_error(tag, tag_color, f"Status HTTP {resp.status_code}")
            return None
    except Exception as e:
        log_error(tag, tag_color, f"Status error: {e}")
        return None

def send_heartbeat(session, tag, tag_color):
    try:
        resp = session.post(f"{BASE_URL}/api/mining/heartbeat", timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                earned = data.get("tokensEarned", 0)
                new_balance = data.get("newBalance", 0)
                epoch = data.get("epochNumber", "?")
                log_success(
                    tag, tag_color,
                    f"Heartbeat OK | "
                    f"Earned: {Colors.GREEN}+{earned:.6f}{Colors.RESET} | "
                    f"Balance: {Colors.YELLOW}{new_balance:.6f}{Colors.RESET} | "
                    f"Epoch: {Colors.WHITE}#{epoch}{Colors.RESET}"
                )
                return True
            elif data.get("disconnected"):
                log_warning(tag, tag_color, "Session disconnected! Auto reconnecting...")
                if connect_mining(session, tag, tag_color):
                    log_success(tag, tag_color, "Reconnected! Resuming heartbeat...")
                    return True
                return False
            else:
                log_warning(tag, tag_color, f"Heartbeat response: {data}")
                return False
        else:
            log_error(tag, tag_color, f"Heartbeat HTTP {resp.status_code}: {resp.text[:200]}")
            return False
    except Exception as e:
        log_error(tag, tag_color, f"Heartbeat error: {e}")
        return False

# ====================== WORKER PER AKUN ======================
def run_account(account, index):
    """Thread worker untuk satu akun"""
    name = account.get("name", f"Akun {index + 1}")
    connect_sid = account.get("connect_sid", "")
    tag_color = COLORS[index % len(COLORS)]
    tag = name

    if not connect_sid:
        log_error(tag, tag_color, "connect_sid kosong! Skip akun ini.")
        return

    # Delay start antar akun supaya tidak spam bersamaan
    if index > 0:
        delay = index * 3
        log_info(tag, tag_color, f"Waiting {delay}s before start...")
        time.sleep(delay)

    log_info(tag, tag_color, f"Cookie: {Colors.DIM}{connect_sid[:25]}...{Colors.RESET}")

    # Create session
    session = create_session(connect_sid)

    # Check auth
    log_info(tag, tag_color, "Checking authentication...")
    user = get_user_info(session, tag, tag_color)
    if user:
        username = user.get("username", user.get("name", "Unknown"))
        log_success(tag, tag_color, f"Logged in as: {Colors.BOLD}{Colors.CYAN}{username}{Colors.RESET}")
    else:
        log_warning(tag, tag_color, "Could not fetch user info, proceeding...")

    # Connect mining
    log_info(tag, tag_color, "Connecting to mining node...")
    if not connect_mining(session, tag, tag_color):
        log_warning(tag, tag_color, "Initial connect failed, will retry...")

    # Check status
    check_status(session, tag, tag_color)

    # Heartbeat loop
    heartbeat_count = 0
    consecutive_errors = 0
    MAX_ERRORS = 5

    log_info(tag, tag_color, f"Heartbeat loop started (interval: {HEARTBEAT_INTERVAL}s)")
    print_separator()

    while True:
        try:
            # Tunggu dengan jitter random
            jitter = random.uniform(-5, 5)
            wait_time = max(30, HEARTBEAT_INTERVAL + jitter)
            time.sleep(wait_time)

            heartbeat_count += 1
            success = send_heartbeat(session, tag, tag_color)

            if success:
                consecutive_errors = 0
            else:
                consecutive_errors += 1
                log_warning(tag, tag_color, f"Errors: {consecutive_errors}/{MAX_ERRORS}")

            # Reconnect jika terlalu banyak error
            if consecutive_errors >= MAX_ERRORS:
                log_warning(tag, tag_color, "Too many errors, full reconnect...")
                session = create_session(connect_sid)
                if connect_mining(session, tag, tag_color):
                    consecutive_errors = 0
                    log_success(tag, tag_color, "Reconnected!")
                else:
                    log_error(tag, tag_color, "Reconnect failed, waiting 30s...")
                    time.sleep(30)

            # Status check setiap 10 heartbeat
            if heartbeat_count % 10 == 0:
                log_info(tag, tag_color, f"Status check (heartbeat #{heartbeat_count})...")
                check_status(session, tag, tag_color)

        except Exception as e:
            log_error(tag, tag_color, f"Unexpected error: {e}")
            consecutive_errors += 1
            time.sleep(10)

# ====================== MAIN ======================
def main():
    print_banner()

    # Load config
    with print_lock:
        print(f"  {Colors.DIM}[{timestamp()}]{Colors.RESET} {Colors.CYAN}ℹ{Colors.RESET}  Loading config.json...")
    accounts = load_config()
    with print_lock:
        print(f"  {Colors.DIM}[{timestamp()}]{Colors.RESET} {Colors.GREEN}✓{Colors.RESET}  Loaded {Colors.BOLD}{len(accounts)}{Colors.RESET} account(s)")
        print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")

    # List semua akun
    for i, acc in enumerate(accounts):
        tag_color = COLORS[i % len(COLORS)]
        name = acc.get("name", f"Akun {i + 1}")
        with print_lock:
            print(f"  {tag_color}[{i + 1}]{Colors.RESET} {name}")
    with print_lock:
        print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}\n")

    # Start thread per akun
    threads = []
    for i, acc in enumerate(accounts):
        t = threading.Thread(target=run_account, args=(acc, i), daemon=True)
        t.start()
        threads.append(t)

    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        with print_lock:
            print(f"\n  {Colors.DIM}{'─' * 50}{Colors.RESET}")
            print(f"  {Colors.YELLOW}⚠  Stopping all nodes...{Colors.RESET}")
            print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")
        sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {Colors.YELLOW}Node stopped by user.{Colors.RESET}")
        sys.exit(0)
