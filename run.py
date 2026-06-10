"""
智能点餐小程序 - 启动入口

运行方式:
    python run.py              # 仅局域网访问
    python run.py --public     # 开启公网访问（需 SSH）
"""

import sys
import subprocess
import threading
import socket
import time
import argparse

from lennox.menu_app import create_app

app = create_app()


def get_lan_ip() -> str:
    """获取本机局域网 IP。"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def start_serveo_tunnel(port: int = 5000):
    """通过 Serveo 建立公网隧道（无需注册）。"""
    print("\n  🌐 正在建立公网隧道 (serveo.net)...")
    print("     首次连接可能需 5-10 秒...\n")

    proc = subprocess.Popen(
        [
            "ssh",
            "-o", "StrictHostKeyChecking=no",
            "-o", "ServerAliveInterval=60",
            "-R", f"80:localhost:{port}",
            "serveo.net",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    # 等待并读取 serveo 返回的公网 URL
    deadline = time.time() + 15
    public_url = ""
    while time.time() < deadline:
        line = proc.stdout.readline()
        if line:
            print(f"     [serveo] {line.strip()}")
            if "https://" in line and "serveo.net" in line:
                # 提取 URL
                import re
                match = re.search(r"https://[^\s]+\.serveo\.net", line)
                if match:
                    public_url = match.group(0)
                    break
        if proc.poll() is not None:
            print("     ❌ Serveo 连接失败，可能是网络问题")
            break
        time.sleep(0.3)

    return public_url, proc


def print_banner(lan_ip: str, port: int, public_url: str = ""):
    """打印启动横幅。"""
    print("\n" + "=" * 58)
    print("         Lennox AI Menu - Smart Ordering")
    print("=" * 58)
    print(f"  Local:        http://localhost:{port}")
    print(f"  LAN (Phone):  http://{lan_ip}:{port}")
    print(f"  Admin:        http://{lan_ip}:{port}/admin")
    print(f"  Guide:        http://{lan_ip}:{port}/guide")
    if public_url:
        print("  " + "-" * 52)
        print(f"  PUBLIC (Internet):")
        print(f"     Customer:  {public_url}")
        print(f"     Admin:     {public_url}/admin")
        print(f"     Guide:     {public_url}/guide")
    print("=" * 58)
    print("  Press Ctrl+C to stop\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="智能点餐小程序")
    parser.add_argument("--public", action="store_true", help="开启公网隧道访问")
    parser.add_argument("--port", type=int, default=5000, help="服务端口")
    args = parser.parse_args()

    port = args.port
    lan_ip = get_lan_ip()
    public_url = ""

    if args.public:
        public_url, tunnel_proc = start_serveo_tunnel(port)

    print_banner(lan_ip, port, public_url)

    try:
        app.run(host="0.0.0.0", port=port, debug=False)
    except KeyboardInterrupt:
        print("\n  服务已停止。")
