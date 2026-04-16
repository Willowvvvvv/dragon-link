"""Dragon Link - AI personality mirroring.

Analyzes recent conversation keywords to determine the dragon's
visual evolution (accessories).
"""

from collections import Counter


TECH_KEYWORDS = {
    "代码", "bug", "api", "数据库", "python", "javascript", "部署",
    "服务器", "算法", "架构", "debug", "git", "docker", "k8s",
    "接口", "编程", "开发", "测试", "性能", "优化", "框架",
}

STRESS_KEYWORDS = {
    "焦虑", "压力", "deadline", "加班", "KPI", "竞品", "市场",
    "融资", "增长", "用户", "流失", "成本", "裁员", "竞争",
    "紧急", "崩溃", "熬夜", "疲惫", "头疼",
}

CREATIVE_KEYWORDS = {
    "设计", "创意", "灵感", "画", "音乐", "视频", "故事",
    "品牌", "美学", "色彩", "排版", "动画", "艺术",
}


def analyze_personality(keywords):
    """Determine accessory based on keyword frequency.

    Returns: "doctor_hat", "devil_horn", "crown", or None
    """
    if len(keywords) < 10:
        return None

    recent = keywords[-100:]
    lower_kw = [k.lower() for k in recent]
    counts = Counter(lower_kw)

    tech_score = sum(1 for k in lower_kw if k in TECH_KEYWORDS)
    stress_score = sum(1 for k in lower_kw if k in STRESS_KEYWORDS)
    creative_score = sum(1 for k in lower_kw if k in CREATIVE_KEYWORDS)

    max_score = max(tech_score, stress_score, creative_score)
    if max_score < 5:
        return None

    if tech_score == max_score:
        return "doctor_hat"
    elif stress_score == max_score:
        return "devil_horn"
    elif creative_score == max_score:
        return "crown"

    return None
