"""
智能点餐小程序 - Flask 应用入口（已加固安全）
"""

import secrets

from flask import Flask


def create_app() -> Flask:
    """
    创建 Flask 应用实例（生产安全配置）。

    安全措施：
        - debug 模式默认关闭
        - 随机 secret_key 每次启动更换
        - 安全响应头自动添加
        - 请求频率限制
        - 管理操作需密码验证

    Returns:
        配置好的 Flask app 对象。
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # 每次启动生成随机密钥（防止 session 伪造）
    app.secret_key = secrets.token_hex(32)

    # 关闭 debug（防止代码泄露）
    app.debug = False
    app.config["PROPAGATE_EXCEPTIONS"] = False

    # 注册安全响应头
    from .security import add_security_headers

    app.after_request(add_security_headers)

    # 注册路由
    from .routes import api

    app.register_blueprint(api)

    # 初始化数据库
    from .models import init_db

    init_db()

    return app
