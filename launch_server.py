"""Windows launcher. Keep paths and configuration out of cmd.exe syntax."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # Embedded Python may omit the script directory.


def listening(port):
    with socket.socket() as sock:
        sock.settimeout(0.2)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def main():
    print("[1/3] 檢查環境設定...")
    if not (ROOT / "node/node.exe").is_file():
        print("找不到 node\\node.exe，請解壓 runtime-node.zip 到專案根目錄。")
        return 1
    if not (ROOT / "config/server.json").is_file():
        subprocess.run([sys.executable, "make_default_config.py"], cwd=ROOT, check=True)

    import config
    ok, messages = config.sanity_report()
    for message in messages:
        print(message)
    if not ok and input("環境檢查未通過，仍要啟動嗎？[y/N] ").strip().lower() != "y":
        return 1

    print("[2/3] 檢查連接埠...")
    services = [
        ("遊戲服", config.LOGIN_PORT, "server", r"..\python\python.exe mock_game_server.py"),
        ("CDN 資源服", config.CDN_PORT, "cdn", r"..\node\node.exe server2.js"),
    ]
    if config.LOGIN_PORT == config.CDN_PORT:
        print("login_port 和 cdn_port 必須不同，請檢查 config/server.json。")
        return 1
    for name, port, folder, command in services:
        if not 1 <= port <= 65535:
            print(f"{name} 連接埠無效：{port}")
            return 1
        if listening(port):
            print(f"{name} 的連接埠 {port} 已在使用中。請確認服務是否已啟動。")
            return 1

    print("[3/3] 啟動服務...")
    for name, port, folder, command in services:
        subprocess.Popen(
            ["cmd.exe", "/d", "/k", f"title {name} - 請勿關閉 && {command}"],
            cwd=ROOT / folder, creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    deadline = time.monotonic() + 15
    pending = {port: name for name, port, _, _ in services}
    while pending and time.monotonic() < deadline:
        for port in list(pending):
            if listening(port):
                print(f"[OK] {pending.pop(port)} 已在監聽 {port}")
        if pending:
            time.sleep(0.3)
    if pending:
        for port, name in pending.items():
            print(f"尚未偵測到 {name} 在監聽 {port}，請查看該視窗的訊息。")
        return 1
    print(f"啟動完成，客戶端主機 = {config.PUBLIC_HOST}。請保留兩個服務視窗。")
    print(r"日誌：runtime\mock-server.log / runtime\cdn-requests.log")
    return 0


if __name__ == "__main__":
    sys.exit(main())
