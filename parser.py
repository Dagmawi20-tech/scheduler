import re
import dateparser
from datetime import datetime, timedelta

SETTINGS = {
    "PREFER_DATES_FROM": "future",
    "PREFER_DAY_OF_MONTH": "first",
    "PARSERS": ["relative-time", "absolute-time"],
    "RETURN_AS_TIMEZONE_AWARE": False,
    "TO_TIMEZONE": "America/Chicago",
}

TIME_KEYWORDS = (
    r"\b(at|on|tomorrow|today|tonight|morning|afternoon|evening|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"next|this|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b"
)

DURATION_PATTERNS = [
    (r"for\s+(\d+)\s*(hour|hours|hr|hrs|h)\b",      "hours"),
    (r"for\s+(\d+)\s*(minute|minutes|min|mins|m)\b", "mins"),
    (r"(\d+)\s*(hour|hours|hr|hrs|h)\b",             "hours"),
    (r"(\d+)\s*(minute|minutes|min|mins|m)\b",       "mins"),
]

def parse_duration(text):
    text = text.lower()
    for pattern, unit in DURATION_PATTERNS:
        m = re.search(pattern, text)
        if m:
            val = int(m.group(1))
            return val * 60 if unit == "hours" else val
    return 60

def strip_duration(text):
    text = re.sub(r"for\s+\d+\s*(hour|hours|hr|hrs|h|minute|minutes|min|mins|m)s?\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\d+\s*(hour|hours|hr|hrs|h|minute|minutes|min|mins|m)s?\b", "", text, flags=re.IGNORECASE)
    return text.strip()

def split_title_and_date(text):
    m = re.search(TIME_KEYWORDS, text, re.IGNORECASE)
    if m:
        title    = text[:m.start()].strip().strip("-,").strip().title() or "Event"
        date_str = text[m.start():].strip()
        return title, date_str
    return text.strip().title(), "today"

def smart_parse_date(date_str):
    result = dateparser.parse(date_str, settings=SETTINGS)
    if result:
        return result
    cleaned = re.sub(r"\bnext\s+", "", date_str, flags=re.IGNORECASE)
    result = dateparser.parse(cleaned, settings=SETTINGS)
    if result:
        return result
    cleaned = re.sub(r"\bthis\s+", "", date_str, flags=re.IGNORECASE)
    result = dateparser.parse(cleaned, settings=SETTINGS)
    if result:
        return result
    return None

def parse_input(text):
    original = text.strip()
    lower    = original.lower()

    # --- list ---
    if lower in ("list", "show", "ls", "l"):
        return {"action": "list"}

    # --- today shortcut ---
    if lower in ("today", "schedule today"):
        return {"action": "list_day", "day": "today"}

    # --- edit ---
    m = re.match(r"(edit|update|change)\s+(.+)", lower)
    if m:
        return {"action": "edit", "query": m.group(2).strip()}

    # --- delete ---
    m = re.match(r"(delete|remove|del|rm)\s+(.+)", lower)
    if m:
        return {"action": "delete", "query": m.group(2).strip()}

    # --- add ---
    if lower.startswith("add") or lower.startswith("schedule") or lower.startswith("book"):
        body = re.sub(r"^(add|schedule|book)[:\s]+", "", original, flags=re.IGNORECASE).strip()

        # Old pipe format: Title | date | time | mins
        pipe = re.match(r"(.+)\|(.+)\|(.+)\|(.+)", body)
        if pipe:
            title = pipe.group(1).strip().title()
            date  = pipe.group(2).strip()
            time  = pipe.group(3).strip()
            dur   = int(pipe.group(4).strip())
            try:
                start = datetime.fromisoformat(f"{date}T{time}")
                end   = start + timedelta(minutes=dur)
                return {
                    "action":   "add",
                    "title":    title,
                    "start":    start.strftime("%Y-%m-%dT%H:%M"),
                    "end":      end.strftime("%Y-%m-%dT%H:%M"),
                    "duration": dur
                }
            except ValueError:
                pass

        # Natural language
        dur             = parse_duration(body)
        clean           = strip_duration(body)
        title, date_str = split_title_and_date(clean)
        parsed          = smart_parse_date(date_str)

        if not parsed:
            return {"action": "unknown", "raw": original}

        end = parsed + timedelta(minutes=dur)
        return {
            "action":   "add",
            "title":    title,
            "start":    parsed.strftime("%Y-%m-%dT%H:%M"),
            "end":      end.strftime("%Y-%m-%dT%H:%M"),
            "duration": dur
        }

    # --- unknown ---
    return {"action": "unknown", "raw": original}