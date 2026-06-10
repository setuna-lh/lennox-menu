"""
一键公网穿透 — 给家人发链接

用法（在项目文件夹打开 CMD）:
    python easy_tunnel.py

会自动试遍所有免费隧道，哪个通就用哪个。
成功后终端打印一个 https://xxx 的链接，
把链接发给家人就行！
"""

import subprocess
import sys
import time
import re

PORT = 5000
SSH = "ssh"


def try_tunnel(name, cmd, url_pattern, timeout=12):
    """尝试启动一个隧道，等待 URL 出现。"""
    print(f"  [{name}] 尝试中...")
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        deadline = time.time() + timeout
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                if proc.poll() is not None:
                    print(f"  [{name}] 连接失败")
                    return None
                time.sleep(0.2)
                continue
            line = line.strip()
            if line:
                print(f"    {line[:80]}")
            match = re.search(url_pattern, line)
            if match:
                url = match.group(0)
                print(f"  [{name}] 成功!")
                return url, proc
        proc.terminate()
    except Exception as e:
        print(f"  [{name}] 出错: {e}")
    return None


def main():
    print("=" * 50)
    print("  正在寻找可用的公网隧道...")
    print("=" * 50)

    # 检查 Flask 是否在运行
    import socket
    try:
        s = socket.create_connection(("localhost", PORT), timeout=1)
        s.close()
    except Exception:
        print("\n[ERROR] 点餐服务未启动！")
        print("请先在另一个 CMD 窗口运行: python run.py")
        print("然后再运行本脚本。")
        sys.exit(1)

    # 隧道列表（按成功率排序）
    tunnels = [
        (
            "pinggy.io",
            [
                SSH, "-o", "StrictHostKeyChecking=no",
                "-o", "ConnectTimeout=8",
                "-p", "443",
                "-R", f"0:localhost:{PORT}",
                "a.pinggy.io",
            ],
            r"https://[a-z0-9]+\.(?:a\.)?pinggy\.(?:link|io|xyz)",
        ),
        (
            "localhost.run",
            [
                SSH, "-o", "StrictHostKeyChecking=no",
                "-o", "ConnectTimeout=8",
                "-R", f"80:localhost:{PORT}",
                "ssh.localhost.run",
            ],
            r"https://[a-z0-9]+\.lhr\.life",
        ),
        (
            "serveo.net",
            [
                SSH, "-o", "StrictHostKeyChecking=no",
                "-o", "ConnectTimeout=8",
                "-R", f"80:localhost:{PORT}",
                "serveo.net",
            ],
            r"https://[^\s]+\.serveo\.net",
        ),
    ]

    for name, cmd, pattern in tunnels:
        result = try_tunnel(name, cmd, pattern)
        if result:
            url, proc = result
            print()
            print("=" * 50)
            print("  SUCCESS! 公网链接已生成")
            print("=" * 50)
            print(f"  {url}")
            print()
            print("  把这个链接发给家人，他们就能点餐了！")
            print("  按 Ctrl+C 停止。")
            print("=" * 50)

            # 保持隧道活跃
            try:
                while True:
                    line = proc.stdout.readline()
                    if not line and proc.poll() is not None:
                        print("\n  隧道断开，请重新运行本脚本")
                        break
                    # 静默保持连接
                    time.sleep(1)
            except KeyboardInterrupt:
                proc.terminate()
                print("\n  隧道已关闭")
            return

    print("\n  所有隧道都失败了 :(")
    print("  请手动下载 cloudflared:")
    print("  https://github.com/cloudflare/cloudflared/releases/latest")
    print("  下载 cloudflared-windows-amd64.exe 放到本文件夹")
    print("  然后运行: cloudflared-windows-amd64.exe tunnel --url http://localhost:5000")


if __name__ == "__main__":
    main()
