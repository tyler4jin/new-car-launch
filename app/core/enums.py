from __future__ import annotations

from enum import Enum


class ResearchCategory(str, Enum):
    battery = "电池技术"
    motor = "汽车电机技术"
    autonomy = "自动驾驶技术"
    cockpit = "座舱技术"
    chip = "芯片技术"
    chassis = "底盘运动技术"
    ai_auto = "AI+汽车应用"


class SourceType(str, Enum):
    preprint = "预印本"
    journal = "期刊/会议"
    index = "学术索引"
    demo = "演示回退数据"


ALL_CATEGORIES = [item.value for item in ResearchCategory]
