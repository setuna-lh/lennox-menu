"""
============================================================
公网隧道 - 唯一推荐方案: Cloudflare Tunnel
============================================================

三步走，3 分钟搞定：

Step 1: 下载 cloudflared.exe
   浏览器打开这个链接，会自动下载:
   https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe

   把下载的 cloudflared-windows-amd64.exe 放到本文件夹 (lennox/)

Step 2: 确保点餐服务正在运行
   python run.py
   （另开一个 CMD 窗口）

Step 3: 启动隧道
   在本文件夹打开 CMD，运行:
   cloudflared-windows-amd64.exe tunnel --url http://localhost:5000

   看到类似这样的输出:
   +--------------------------------------------------------------------------------------------+
   |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable):  |
   |  https://xxxx-xxxx-xxxx.trycloudflare.com                                                   |
   +--------------------------------------------------------------------------------------------+

   把 https://xxxx.trycloudflare.com 发给任何人，就能点餐了！

============================================================
备选方案: 如果想自己搭建，可以用 frp + 云服务器
============================================================
"""

if __name__ == "__main__":
    print(__doc__)
