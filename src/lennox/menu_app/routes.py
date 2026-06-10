"""
API 路由 - 所有前端请求接口（已加固安全）

安全措施:
    - 管理操作需登录验证
    - 全 API 请求频率限制
    - 输入清理防注入
    - 安全响应头自动注入
"""

import json
from typing import Any

from flask import Blueprint, Response, jsonify, render_template, request, session

from .ai_engine import MOOD_MAP, TASTE_OPTIONS, draw_fortune, recommend
from .models import get_db
from .security import (
    ADMIN_PASSWORD,
    admin_limiter,
    api_limiter,
    limit_rate,
    require_admin,
    sanitize_input,
    verify_admin_password,
)

api = Blueprint("api", __name__)


# ============================================
# 页面路由（公开）
# ============================================

@api.route("/")
def customer_page() -> str:
    """顾客点餐主页面。"""
    return render_template("customer.html")


@api.route("/admin")
def admin_page() -> str:
    """管理员菜品管理页面。"""
    return render_template("admin.html")


@api.route("/guide")
def guide_page() -> str:
    """手机访问指引页（包含二维码）。"""
    return render_template("guide.html")


# ============================================
# 管理员登录 API
# ============================================

@api.route("/api/admin/login", methods=["POST"])
def admin_login():
    """管理员登录。"""
    data = request.get_json() or {}
    password = sanitize_input(data.get("password", ""), max_length=50)

    if verify_admin_password(password):
        session["is_admin"] = True
        return jsonify({"success": True, "message": "登录成功"})
    return jsonify({"success": False, "error": "密码错误"}), 401


@api.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    """管理员登出。"""
    session.pop("is_admin", None)
    return jsonify({"success": True, "message": "已登出"})


@api.route("/api/admin/status", methods=["GET"])
def admin_status():
    """检查管理员登录状态。"""
    return jsonify({"is_admin": bool(session.get("is_admin"))})


# ============================================
# 菜品 CRUD API
# ============================================

def _dish_row_to_dict(row: Any) -> dict:
    """将数据库 Row 转为字典。"""
    if row is None:
        return {}
    d = dict(row)
    d["tags"] = json.loads(d.get("tags", "[]"))
    return d


@api.route("/api/dishes", methods=["GET"])
@limit_rate(api_limiter)
def get_dishes():
    """获取所有菜品（公开）。"""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM dishes WHERE is_available=1 ORDER BY category, id"
    ).fetchall()
    conn.close()
    return jsonify([_dish_row_to_dict(r) for r in rows])


@api.route("/api/dishes", methods=["POST"])
@limit_rate(admin_limiter)
@require_admin
def add_dish():
    """添加新菜品（需管理员登录）。"""
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "菜品名称不能为空"}), 400

    name = sanitize_input(data["name"], max_length=50)
    category = sanitize_input(data.get("category", "其他"), max_length=20)
    description = sanitize_input(data.get("description", ""), max_length=200)
    emoji = sanitize_input(data.get("image_emoji", "🍽️"), max_length=5)
    price = max(0, min(data.get("price", 0), 99999))
    tags = [sanitize_input(t, 20) for t in data.get("tags", [])[:10]]
    spice = max(0, min(data.get("spice_level", 0), 5))
    calories = max(0, min(data.get("calories", 0), 9999))

    conn = get_db()
    conn.execute(
        "INSERT INTO dishes (name, category, price, image_emoji, description, tags, spice_level, calories) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (name, category, price, emoji, description, json.dumps(tags, ensure_ascii=False), spice, calories),
    )
    conn.commit()
    new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return jsonify({"id": new_id, "message": "添加成功"}), 201


@api.route("/api/dishes/<int:dish_id>", methods=["PUT"])
@limit_rate(admin_limiter)
@require_admin
def update_dish(dish_id: int):
    """更新菜品信息（需管理员登录）。"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "无更新数据"}), 400

    conn = get_db()
    existing = conn.execute("SELECT * FROM dishes WHERE id=?", (dish_id,)).fetchone()
    if not existing:
        conn.close()
        return jsonify({"error": "菜品不存在"}), 404

    fields = []
    values = []
    for key in ["name", "category", "image_emoji", "description"]:
        if key in data:
            fields.append(f"{key}=?")
            max_len = 200 if key == "description" else 50
            values.append(sanitize_input(str(data[key]), max_len))
    if "price" in data:
        fields.append("price=?")
        values.append(max(0, min(float(data["price"]), 99999)))
    if "tags" in data:
        fields.append("tags=?")
        values.append(json.dumps([sanitize_input(t, 20) for t in data["tags"][:10]], ensure_ascii=False))
    if "spice_level" in data:
        fields.append("spice_level=?")
        values.append(max(0, min(int(data["spice_level"]), 5)))
    if "calories" in data:
        fields.append("calories=?")
        values.append(max(0, min(int(data["calories"]), 9999)))

    if fields:
        values.append(dish_id)
        conn.execute(f"UPDATE dishes SET {', '.join(fields)} WHERE id=?", values)
        conn.commit()

    updated = conn.execute("SELECT * FROM dishes WHERE id=?", (dish_id,)).fetchone()
    conn.close()
    return jsonify(_dish_row_to_dict(updated))


@api.route("/api/dishes/<int:dish_id>", methods=["DELETE"])
@limit_rate(admin_limiter)
@require_admin
def delete_dish(dish_id: int):
    """删除菜品（需管理员登录）。"""
    conn = get_db()
    conn.execute("UPDATE dishes SET is_available=0 WHERE id=?", (dish_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "已下架"})


# ============================================
# AI 推荐 API（公开，有限流）
# ============================================

@api.route("/api/recommend", methods=["POST"])
@limit_rate(api_limiter)
def get_recommendation():
    """AI 智能推荐接口。"""
    data = request.get_json() or {}
    mood = sanitize_input(data.get("mood", "开心"), max_length=10)
    taste = sanitize_input(data.get("taste", "什么都行"), max_length=10)

    fortune = draw_fortune()

    conn = get_db()
    rows = conn.execute("SELECT * FROM dishes WHERE is_available=1").fetchall()
    conn.close()
    dishes = [_dish_row_to_dict(r) for r in rows]

    recommended = recommend(dishes, mood, taste, fortune, top_n=6)
    mood_msg = MOOD_MAP.get(mood, {}).get("message", "享受美食吧！")

    return jsonify({
        "mood": mood, "taste": taste,
        "fortune": fortune, "mood_message": mood_msg,
        "recommendations": recommended, "total_dishes": len(dishes),
    })


@api.route("/api/fortune", methods=["GET"])
@limit_rate(api_limiter)
def get_fortune():
    """获取运势签。"""
    return jsonify(draw_fortune())


@api.route("/api/options", methods=["GET"])
def get_options():
    """获取心情和口味选项。"""
    return jsonify({
        "moods": [
            {"key": k, "label": k, "emoji": v.get("boost_tags", [""])[0]}
            for k, v in MOOD_MAP.items()
        ],
        "tastes": TASTE_OPTIONS,
    })


# ============================================
# 订单 API（公开，有限流）
# ============================================

@api.route("/api/order", methods=["POST"])
@limit_rate(api_limiter)
def create_order():
    """提交订单。"""
    data = request.get_json()
    if not data or not data.get("items"):
        return jsonify({"error": "请选择菜品"}), 400

    items = data["items"][:20]  # 最多 20 项
    total = sum(
        max(0, min(item.get("price", 0), 99999)) * max(1, min(item.get("quantity", 1), 99))
        for item in items
    )

    conn = get_db()
    conn.execute(
        "INSERT INTO orders (items, total_price, mood, taste, fortune) VALUES (?, ?, ?, ?, ?)",
        (
            json.dumps(items, ensure_ascii=False),
            total,
            sanitize_input(data.get("mood", ""), 10),
            sanitize_input(data.get("taste", ""), 10),
            sanitize_input(data.get("fortune", ""), 10),
        ),
    )
    conn.commit()
    order_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()

    return jsonify({"order_id": order_id, "total_price": round(total, 2), "message": "下单成功！"})


@api.route("/api/orders", methods=["GET"])
@limit_rate(admin_limiter)
@require_admin
def get_orders():
    """获取历史订单（需管理员登录）。"""
    conn = get_db()
    rows = conn.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT 50").fetchall()
    conn.close()
    orders = []
    for r in rows:
        o = dict(r)
        o["items"] = json.loads(o["items"])
        orders.append(o)
    return jsonify(orders)
