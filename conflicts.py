from datetime import datetime, timedelta

def check_conflict(start, end, events):
    ns = datetime.fromisoformat(start)
    ne = datetime.fromisoformat(end)
    return [e for e in events
            if datetime.fromisoformat(e["start"]) < ne
            and datetime.fromisoformat(e["end"]) > ns]

def suggest_slots(start, duration_mins, events, count=3):
    origin = datetime.fromisoformat(start)
    slots = []
    step = 1

    # Spiral outward from the requested time — alternating before and after
    while len(slots) < count:
        for direction in (-1, 1):
            candidate = origin + timedelta(minutes=30 * step * direction)
            # Don't suggest times in the past
            if candidate < datetime.now():
                continue
            end = candidate + timedelta(minutes=duration_mins)
            if not check_conflict(candidate.strftime("%Y-%m-%dT%H:%M"),
                                  end.strftime("%Y-%m-%dT%H:%M"), events):
                slot = (
                    candidate.strftime("%Y-%m-%dT%H:%M"),
                    end.strftime("%Y-%m-%dT%H:%M"),
                    candidate.strftime("%A %b %d at %I:%M %p")
                )
                if slot not in slots:
                    slots.append(slot)
            if len(slots) == count:
                break
        step += 1

    return slots