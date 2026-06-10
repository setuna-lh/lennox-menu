"""
AI 推荐引擎 - 基于心情、口味、运势的多维度菜品匹配模型

推荐逻辑:
    1. 口味匹配: 根据用户选择的口味偏好，加权匹配菜品标签
    2. 心情补偿: 不同心情状态下，推荐具有"治愈"属性的菜品
    3. 运势增强: 根据当日运势抽签结果，推荐"幸运"菜品类别
    4. 综合评分: 多维度加权求和，TOP-N 推荐
"""

import random
from typing import Any

# ==========================================
# 运势签文库
# ==========================================
FORTUNE_POOL = [
    {"level": "大吉", "emoji": "🌟", "text": "今日运势极佳！做什么都顺风顺水，适合尝试新事物！", "lucky_cat": "海鲜", "multiplier": 1.5},
    {"level": "吉", "emoji": "✨", "text": "运势不错，贵人运强，适合与好友聚餐分享美食。", "lucky_cat": "火锅", "multiplier": 1.3},
    {"level": "中吉", "emoji": "🍀", "text": "稳中有进，保持好心情，美食会给你带来惊喜。", "lucky_cat": "荤菜", "multiplier": 1.2},
    {"level": "小吉", "emoji": "🌈", "text": "平淡中见真味，简单的一餐也能很幸福。", "lucky_cat": "轻食", "multiplier": 1.1},
    {"level": "末吉", "emoji": "☁️", "text": "略有不顺？来份甜品给自己打打气吧！", "lucky_cat": "甜品", "multiplier": 1.0},
    {"level": "凶", "emoji": "🌧️", "text": "今日宜宅、宜吃火锅驱赶霉运，不宜加班。", "lucky_cat": "火锅", "multiplier": 1.4},
    {"level": "大凶", "emoji": "⚡", "text": "能量不足！急需高热量美食补充元气！", "lucky_cat": "荤菜", "multiplier": 1.6},
]

# ==========================================
# 心情→推荐属性映射
# ==========================================
MOOD_MAP = {
    "开心": {"boost_tags": ["甜食", "聚餐", "人气"], "avoid_tags": [], "message": "心情好更要犒劳自己！"},
    "难过": {"boost_tags": ["甜食", "治愈", "滋补"], "avoid_tags": ["辣", "重口味"], "message": "吃点甜的，心情会好起来的~"},
    "疲惫": {"boost_tags": ["滋补", "高蛋白", "下饭"], "avoid_tags": ["清淡"], "message": "来点硬菜，补充满满能量！"},
    "焦虑": {"boost_tags": ["清淡", "低卡", "治愈"], "avoid_tags": ["辣", "重口味", "高热量"], "message": "舒缓身心，清淡饮食帮你放松。"},
    "兴奋": {"boost_tags": ["聚餐", "重口味", "辣"], "avoid_tags": ["清淡"], "message": "热情洋溢，适合来场味蕾冒险！"},
    "无聊": {"boost_tags": ["辣", "异域", "开胃", "酸辣"], "avoid_tags": ["清淡"], "message": "刺激一下味蕾，让无聊退散！"},
    "浪漫": {"boost_tags": ["西式", "精致", "甜食"], "avoid_tags": ["重口味", "辣"], "message": "精致美食配浪漫心情，完美~"},
    "emo": {"boost_tags": ["甜食", "治愈", "下午茶", "小吃"], "avoid_tags": ["清淡"], "message": "没有什么是一顿美食解决不了的！"},
}

# ==========================================
# 口味偏好关键词
# ==========================================
TASTE_OPTIONS = ["辣", "清淡", "酸甜", "甜食", "酸辣", "重口味", "什么都行"]


def draw_fortune() -> dict[str, Any]:
    """
    运势抽签。

    Returns:
        运势结果字典，包含等级、emoji、签文、幸运类别等。
    """
    # 加权随机：好签概率更高（60% 吉以上）
    weights = [0.12, 0.15, 0.18, 0.15, 0.15, 0.15, 0.10]
    fortune = random.choices(FORTUNE_POOL, weights=weights, k=1)[0]
    return fortune


def recommend(
    dishes: list[dict],
    mood: str,
    taste_pref: str,
    fortune: dict,
    top_n: int = 5,
) -> list[dict]:
    """
    多维度菜品推荐模型。

    Args:
        dishes: 菜品列表，每个菜品为 dict。
        mood: 用户心情。
        taste_pref: 用户口味偏好。
        fortune: 运势结果。
        top_n: 推荐数量。

    Returns:
        评分最高的 top_n 个菜品，附带推荐理由。
    """
    mood_cfg = MOOD_MAP.get(mood, MOOD_MAP["无聊"])
    mood_boost = set(mood_cfg["boost_tags"])
    mood_avoid = set(mood_cfg["avoid_tags"])

    scored = []
    for dish in dishes:
        score = 10.0  # 基础分
        tags = set(dish.get("tags", []))

        # --- 口味匹配分（权重 3.0）---
        if taste_pref and taste_pref != "什么都行":
            if taste_pref in tags:
                score += 3.0
            # 相近口味加分
            if taste_pref == "辣":
                if any(t in tags for t in ["微辣", "辣", "重口味", "酸辣"]):
                    score += 1.5
            elif taste_pref == "清淡":
                if any(t in tags for t in ["清淡", "低卡", "低脂", "健康"]):
                    score += 1.5
            elif taste_pref == "甜食":
                if any(t in tags for t in ["甜食", "治愈", "下午茶"]):
                    score += 1.5
            elif taste_pref == "酸辣":
                if any(t in tags for t in ["酸辣", "开胃"]):
                    score += 1.5
            elif taste_pref == "重口味":
                if any(t in tags for t in ["重口味", "辣", "下饭"]):
                    score += 1.5

        # --- 心情匹配分（权重 2.0）---
        mood_match = len(mood_boost & tags)
        mood_penalty = len(mood_avoid & tags)
        score += mood_match * 2.0
        score -= mood_penalty * 2.0

        # --- 运势加权（权重 1.5）---
        lucky_cat = fortune.get("lucky_cat", "")
        if dish.get("category") == lucky_cat:
            score *= fortune.get("multiplier", 1.0)

        # --- 人气/销量加权（模拟，权重 0.5）---
        score += random.uniform(0, 2.0)

        # --- 生成推荐理由 ---
        reasons = []
        if mood_match > 0:
            reasons.append(f"适合「{mood}」的心情")
        if taste_pref and taste_pref in tags:
            reasons.append(f"符合「{taste_pref}」口味偏好")
        if dish.get("category") == lucky_cat:
            reasons.append(f"今日运势幸运品类：{lucky_cat}")

        if not reasons:
            reasons.append("综合评分优秀")

        scored.append({**dish, "ai_score": round(score, 1), "ai_reason": " + ".join(reasons)})

    # 按分数降序排列
    scored.sort(key=lambda x: x["ai_score"], reverse=True)

    return scored[:top_n]
