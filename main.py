from storage import load_events, save_events
from conflicts import check_conflict, suggest_slots
from parser import parse_input
from rich.console import Console
from rich.table import Table
from rich import box
from rich.panel import Panel
from rich.text import Text

console = Console()
pending = None

def handle(user_input):
    global pending

    if pending and user_input.strip() in ("1", "2", "3"):
        idx = int(user_input.strip()) - 1
        start, end, _ = pending["slots"][idx]
        event = {"title": pending["title"], "start": start, "end": end}
        events = load_events()
        events.append(event)
        save_events(events)
        pending = None
        console.print(f"\n  ✅ Booked '[green]{event['title']}[/green]' at [cyan]{start}[/cyan]\n")
        return None

    cmd = parse_input(user_input)

    if cmd["action"] in ("list", "list_day"):
        from datetime import datetime
        events   = load_events()
        today    = cmd["action"] == "list_day"
        filtered = []

        if today:
            today_str = datetime.now().strftime("%Y-%m-%d")
            filtered  = [e for e in events if e["start"].startswith(today_str)]
        else:
            filtered = events

        if not filtered:
            msg = "No events scheduled for today." if today else "No events scheduled yet."
            console.print(f"\n  [yellow]{msg}[/yellow]\n")
            return None

        title_label = "📅  Today's Schedule" if today else "📅  All Events"
        console.print(f"\n  [bold cyan]{title_label}[/bold cyan]")

        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("#",        style="dim",        width=4)
        table.add_column("Title",    style="bold white", width=24)
        table.add_column("Date",     style="cyan",       width=14)
        table.add_column("Time",     style="green",      width=10)
        table.add_column("Duration", style="yellow",     width=10)

        for i, e in enumerate(filtered):
            start = datetime.fromisoformat(e["start"])
            end   = datetime.fromisoformat(e["end"])
            mins  = int((end - start).total_seconds() / 60)
            table.add_row(
                str(i + 1),
                e["title"],
                start.strftime("%a %b %d"),
                start.strftime("%I:%M %p"),
                f"{mins} mins"
            )

        console.print()
        console.print(table)
        console.print()
        return None

    elif cmd["action"] == "add":
        events = load_events()
        conflicts = check_conflict(cmd["start"], cmd["end"], events)
        if conflicts:
            names = ", ".join(c["title"] for c in conflicts)
            slots = suggest_slots(cmd["start"], cmd["duration"], events)
            pending = {"title": cmd["title"], "slots": slots}
            console.print(f"\n  [red]⚠️  Conflict with:[/red] [bold]{names}[/bold]\n")
            console.print("  [yellow]Nearby free slots:[/yellow]")
            for i, s in enumerate(slots):
                console.print(f"    [cyan]{i+1}.[/cyan] {s[2]}")
            console.print("\n  [dim]Type 1, 2, or 3 to book.[/dim]\n")
        else:
            events.append({"title": cmd["title"],
                           "start": cmd["start"],
                           "end":   cmd["end"]})
            save_events(events)
            console.print(f"\n  ✅ Scheduled '[green]{cmd['title']}[/green]' on [cyan]{cmd['start']}[/cyan]\n")
        return None
    
    elif cmd["action"] == "edit":
        from datetime import datetime
        events = load_events()
        query  = cmd["query"]

        # Find the event by number or title
        target_idx = None
        if query.isdigit():
            idx = int(query) - 1
            if 0 <= idx < len(events):
                target_idx = idx
        else:
            for i, e in enumerate(events):
                if query in e["title"].lower():
                    target_idx = i
                    break

        if target_idx is None:
            console.print("\n  [red]Event not found.[/red]\n")
            return None

        old = events[target_idx]
        console.print(f"\n  Editing: [bold]{old['title']}[/bold] — {old['start']}")
        console.print("  [dim]Press Enter to keep the current value.[/dim]\n")

        # Title
        new_title = console.input(f"  New title [[cyan]{old['title']}[/cyan]]: ").strip()
        if not new_title:
            new_title = old["title"]

        # Date
        old_start = datetime.fromisoformat(old["start"])
        new_date  = console.input(f"  New date [[cyan]{old_start.strftime('%Y-%m-%d')}[/cyan]]: ").strip()
        if not new_date:
            new_date = old_start.strftime("%Y-%m-%d")

        # Time
        new_time = console.input(f"  New time [[cyan]{old_start.strftime('%H:%M')}[/cyan]]: ").strip()
        if not new_time:
            new_time = old_start.strftime("%H:%M")

        # Duration
        old_end  = datetime.fromisoformat(old["end"])
        old_dur  = int((old_end - old_start).total_seconds() / 60)
        new_dur  = console.input(f"  New duration in mins [[cyan]{old_dur}[/cyan]]: ").strip()
        new_dur  = int(new_dur) if new_dur.isdigit() else old_dur

        # Build new event
        try:
            new_start = datetime.fromisoformat(f"{new_date}T{new_time}")
        except ValueError:
            console.print("\n  [red]Invalid date or time format.[/red]\n")
            return None

        from datetime import timedelta
        new_end = new_start + timedelta(minutes=new_dur)

        # Check conflicts excluding the event being edited
        others    = [e for i, e in enumerate(events) if i != target_idx]
        conflicts = check_conflict(new_start.strftime("%Y-%m-%dT%H:%M"),
                                   new_end.strftime("%Y-%m-%dT%H:%M"), others)
        if conflicts:
            names = ", ".join(c["title"] for c in conflicts)
            console.print(f"\n  [red]⚠️  Conflict with: {names}[/red]")
            console.print("  [dim]Edit cancelled. Try a different time.[/dim]\n")
            return None

        events[target_idx] = {
            "title": new_title,
            "start": new_start.strftime("%Y-%m-%dT%H:%M"),
            "end":   new_end.strftime("%Y-%m-%dT%H:%M")
        }
        save_events(events)
        console.print(f"\n  ✅ Updated '[green]{new_title}[/green]' on [cyan]{new_start.strftime('%Y-%m-%dT%H:%M')}[/cyan]\n")
        return None

    elif cmd["action"] == "delete":
        events = load_events()
        query = cmd["query"]
        if query.isdigit():
            idx = int(query) - 1
            if 0 <= idx < len(events):
                removed = events.pop(idx)
                save_events(events)
                console.print(f"\n  🗑️  [red]Deleted '[/red][bold]{removed['title']}[/bold][red]'[/red]\n")
                return None
        else:
            for i, e in enumerate(events):
                if query in e["title"].lower():
                    removed = events.pop(i)
                    save_events(events)
                    console.print(f"\n  🗑️  [red]Deleted '[/red][bold]{removed['title']}[/bold][red]'[/red]\n")
                    return None
        console.print("\n  [red]Event not found.[/red]\n")
        return None

    console.print("\n  [dim]Didn't understand that.[/dim]")
    console.print("  [dim]Format: add: Title | YYYY-MM-DD | HH:MM | mins[/dim]\n")
    return None


def check_upcoming():
    from datetime import datetime
    now    = datetime.now()
    events = load_events()
    soon   = []
    for e in events:
        start = datetime.fromisoformat(e["start"])
        mins_away = (start - now).total_seconds() / 60
        if 0 < mins_away <= 60:
            soon.append((e, int(mins_away)))

    if soon:
        console.print(Panel.fit(
            Text("⏰  Upcoming in the next hour!", style="bold yellow", justify="center"),
            border_style="yellow"
        ))
        for e, mins in soon:
            console.print(f"  [yellow]→[/yellow] [bold]{e['title']}[/bold] [dim]in {mins} mins[/dim]")
        console.print()

if __name__ == "__main__":
    console.print(Panel.fit(
        Text("📅  My Scheduler", style="bold cyan", justify="center"),
        border_style="cyan"
    ))
    console.print("[dim]  Commands: add / list / delete / quit[/dim]")
    console.print("[dim]  Format:   add: Title | YYYY-MM-DD | HH:MM | mins[/dim]\n")
    check_upcoming()

    while True:
        try:
            user = console.input("[bold cyan]You:[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user.lower() in ("quit", "exit", "q"):
            console.print("\n[cyan]Bye! 👋[/cyan]\n")
            break
        handle(user)