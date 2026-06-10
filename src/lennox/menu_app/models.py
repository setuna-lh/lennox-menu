"""
数据库模型 - SQLite 引擎

数据表:
    - dishes: 菜品信息
    - orders: 订单记录
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).resolve().parent / "menu_data.db"


def get_db() -> sqlite3.Connection:
    """获取数据库连接。"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    """初始化数据库表结构并插入默认菜品。"""
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS dishes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            price       REAL    NOT NULL,
            image_emoji TEXT    DEFAULT '🍽️',
            description TEXT    DEFAULT '',
            tags        TEXT    DEFAULT '[]',
            spice_level INTEGER DEFAULT 0,
            calories    INTEGER DEFAULT 0,
            is_available INTEGER DEFAULT 1,
            created_at  TEXT    DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            items       TEXT    NOT NULL,
            total_price REAL    NOT NULL,
            mood        TEXT    DEFAULT '',
            taste       TEXT    DEFAULT '',
            fortune     TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    conn.commit()

    # 如果表为空，插入默认菜品
    count = conn.execute("SELECT COUNT(*) FROM dishes").fetchone()[0]
    if count == 0:
        _insert_seed_dishes(conn)

    conn.close()


def _insert_seed_dishes(conn: sqlite3.Connection) -> None:
    """插入默认菜品数据。"""
    dishes = [
        ("麻辣小龙虾", "海鲜", 68.0, "🦞", "鲜香麻辣，秘制酱汁，每一口都过瘾", '["辣","重口味","高蛋白"]', 4, 350, 1),
        ("番茄牛腩煲", "荤菜", 45.0, "🍲", "酸甜浓郁，牛腩软烂，暖胃首选", '["酸甜","滋补","家常"]', 1, 420, 1),
        ("清蒸鲈鱼", "海鲜", 58.0, "🐟", "鲜嫩清甜，原汁原味，低脂健康", '["清淡","低脂","高蛋白"]', 0, 180, 1),
        ("宫保鸡丁", "荤菜", 32.0, "🍗", "经典川味，花生酥脆，鸡肉嫩滑", '["微辣","下饭","经典"]', 2, 380, 1),
        ("寿司拼盘", "日料", 78.0, "🍣", "新鲜刺身与手握寿司的完美组合", '["清淡","精致","生鲜"]', 0, 320, 1),
        ("巧克力熔岩蛋糕", "甜品", 28.0, "🍫", "外酥内流心，甜蜜治愈系甜点", '["甜食","治愈","下午茶"]', 0, 550, 1),
        ("芒果糯米饭", "甜品", 22.0, "🥭", "热带风情，椰香四溢，甜蜜满分", '["甜食","清爽","东南亚"]', 0, 300, 1),
        ("凯撒沙拉", "轻食", 35.0, "🥗", "罗马生菜+帕尔玛干酪，轻体之选", '["清淡","低卡","健康"]', 0, 200, 1),
        ("黑椒牛排", "西餐", 88.0, "🥩", "澳洲谷饲牛，五分熟完美口感", '["西式","高蛋白","精致"]', 1, 520, 1),
        ("冬阴功汤", "东南亚", 38.0, "🍜", "酸辣浓郁，泰式风味，开胃必点", '["酸辣","异域","开胃"]', 3, 180, 1),
        ("四川火锅套餐", "火锅", 128.0, "🫕", "牛油锅底，配九宫格菜品，超满足", '["辣","重口味","聚餐"]', 5, 800, 1),
        ("珍珠奶茶", "饮品", 15.0, "🧋", "Q弹珍珠+浓郁奶茶，快乐源泉", '["甜食","人气","下午茶"]', 0, 350, 1),
        ("杨枝甘露", "甜品", 18.0, "🥤", "芒果西柚椰浆，港式经典甜品", '["甜食","清爽","港式"]', 0, 250, 1),
        ("红油抄手", "小吃", 20.0, "🥟", "皮薄馅大，红油飘香，一口一个", '["辣","川味","小吃"]', 3, 260, 1),
        ("抹茶冰淇淋", "甜品", 16.0, "🍦", "日式抹茶，微苦回甘，消暑圣品", '["甜食","清爽","日式"]', 0, 180, 1),
        ("酸菜鱼", "荤菜", 52.0, "🐠", "酸爽过瘾，嫩滑鱼片，下饭神器", '["酸辣","下饭","川味"]', 2, 350, 1),
    ]
    conn.executemany(
        "INSERT INTO dishes (name, category, price, image_emoji, description, tags, spice_level, calories, is_available) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        dishes,
    )
    conn.commit()
