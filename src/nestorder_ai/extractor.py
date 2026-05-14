from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from .message_cleaner import normalize_messages
from .schemas import Recurrence, TaskEvent

TASK_KEYWORDS = [
    "提交",
    "上传",
    "确认",
    "开会",
    "会议",
    "答辩",
    "报告",
    "作业",
    "考试",
    "面试",
    "体检",
    "复诊",
    "打针",
    "缴费",
    "报名",
    "截止",
    "提醒",
    "deadline",
    "submit",
    "meeting",
    "interview",
    "report",
]

CASUAL_HINTS = ["奶茶", "外卖", "开黑", "聚餐", "游戏", "好吃", "电影"]


@dataclass
class RuleBasedExtractor:
    """Deterministic fallback for the report's LLM extraction stage.

    The original project used a LoRA-tuned Qwen model. This public version keeps the
    same output contract and provides a local rule engine so the full AI chain can run
    without private model weights.
    """

    default_duration_minutes: int = 60

    def extract(self, messages: str | list[str], base_date: date | None = None) -> list[TaskEvent]:
        base_date = base_date or date.today()
        lines = normalize_messages(messages)
        tasks: list[TaskEvent] = []
        for line in lines:
            if not self._looks_task_like(line):
                continue
            task = self._line_to_task(line, base_date)
            if task:
                tasks.append(task)
        return self._deduplicate(tasks)

    def _looks_task_like(self, line: str) -> bool:
        lower = line.lower()
        if any(keyword.lower() in lower for keyword in TASK_KEYWORDS):
            return True
        if re.search(r"(周[一二三四五六日天]|星期[一二三四五六日天]|明天|后天|\d{1,2}月\d{1,2}日|\d{1,2}:\d{2})", line):
            return not any(hint in line for hint in CASUAL_HINTS)
        return False

    def _line_to_task(self, line: str, base_date: date) -> TaskEvent:
        start = infer_datetime(line, base_date)
        title = summarize_title(line)
        return TaskEvent(
            title=title,
            start_time=start.isoformat(timespec="minutes") if start else None,
            duration_minutes=infer_duration(line),
            priority=infer_priority(line),
            category=infer_category(line),
            location=infer_location(line),
            recurrence=infer_recurrence(line),
            source=line,
            confidence=0.64 if start is None else 0.78,
        )

    def _deduplicate(self, tasks: list[TaskEvent]) -> list[TaskEvent]:
        seen: set[tuple[str, str | None]] = set()
        result: list[TaskEvent] = []
        for task in tasks:
            key = (task.title, task.start_time)
            if key in seen:
                continue
            seen.add(key)
            result.append(task)
        return result


def infer_datetime(text: str, base_date: date) -> datetime | None:
    day = infer_date(text, base_date)
    clock = infer_time(text)
    if day is None and clock is None:
        return None
    if day is None:
        day = base_date
    if clock is None:
        clock = time(9, 0)
    return datetime.combine(day, clock)


def infer_date(text: str, base_date: date) -> date | None:
    if "明天" in text:
        return base_date + timedelta(days=1)
    if "后天" in text:
        return base_date + timedelta(days=2)
    month_day = re.search(r"(\d{1,2})月(\d{1,2})[日号]?", text)
    if month_day:
        month, day = int(month_day.group(1)), int(month_day.group(2))
        year = base_date.year
        candidate = date(year, month, day)
        if candidate < base_date - timedelta(days=30):
            candidate = date(year + 1, month, day)
        return candidate
    weekday_match = re.search(r"(下)?周([一二三四五六日天])|星期([一二三四五六日天])", text)
    if weekday_match:
        target_char = weekday_match.group(2) or weekday_match.group(3)
        weekday_map = {"一": 0, "二": 1, "三": 2, "四": 3, "五": 4, "六": 5, "日": 6, "天": 6}
        target = weekday_map[target_char]
        delta = (target - base_date.weekday()) % 7
        if delta == 0 or weekday_match.group(1):
            delta += 7
        return base_date + timedelta(days=delta)
    return None


def infer_time(text: str) -> time | None:
    match = re.search(r"(\d{1,2})[:：点](\d{1,2})?", text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        if ("下午" in text or "晚上" in text or "晚" in text) and hour < 12:
            hour += 12
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return time(hour, minute)
    if "早" in text or "上午" in text or "课前" in text:
        return time(8, 0)
    if "中午" in text:
        return time(12, 0)
    if "下午" in text:
        return time(15, 0)
    if "下班前" in text:
        return time(17, 30)
    if "晚上" in text or "晚" in text:
        return time(20, 0)
    return None


def infer_duration(text: str) -> int:
    match = re.search(r"(\d+)\s*(分钟|分|小时|h)", text, re.IGNORECASE)
    if not match:
        return 60
    value = int(match.group(1))
    unit = match.group(2).lower()
    return value * 60 if unit in {"小时", "h"} else value


def infer_priority(text: str) -> int:
    if re.search(r"紧急|必须|逾期|影响|截止|答辩|考试|urgent|deadline", text, re.IGNORECASE):
        return 1
    if re.search(r"复诊|体检|医院|打针|缴费", text):
        return 2
    if re.search(r"尽快|下班前|本周|周五|报告|提交|上传|确认", text):
        return 2
    return 3


def infer_category(text: str) -> str:
    if re.search(r"作业|课程|实验|论文|答辩|考试|学校|教务|课", text):
        return "study"
    if re.search(r"工作|客户|项目|会议|面试|HR|下班", text, re.IGNORECASE):
        return "work"
    if re.search(r"体检|复诊|睡眠|健康|打针|医院", text):
        return "health"
    if re.search(r"家庭|宝宝|家长|父母|孩子|账单", text):
        return "family"
    if re.search(r"买|取|缴费|打印|生活", text):
        return "life"
    return "other"


def infer_location(text: str) -> str | None:
    patterns = [
        r"(\d{3,4}实验室)",
        r"([A-Za-z]座\d{2,4})",
        r"(社区医院|校医院|医院|会议室)",
        r"到([^，。；; ]{2,12})",
        r"在([^，。；; ]{2,12})",
        r"至([^，。；; ]{2,12})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    return None


def infer_recurrence(text: str) -> Recurrence:
    if "每天" in text:
        return Recurrence(type="daily", detail="每天")
    if "每周" in text:
        return Recurrence(type="weekly", detail=text)
    if "每月" in text:
        return Recurrence(type="monthly", detail=text)
    return Recurrence(type="single")


def summarize_title(text: str) -> str:
    text = re.sub(r"^\s*[\[【].*?[\]】]", "", text)
    text = re.sub(r"[，。；;].*$", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 34:
        text = text[:34].rstrip() + "..."
    return text or "未命名任务"
