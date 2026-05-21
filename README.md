# 📅 My Scheduler

A terminal-based scheduling app built from scratch in one week to learn Python. Type naturally to schedule events, get conflict warnings, and manage your day — no AI, no internet, no frameworks required.

---

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

---

## Prerequisites

What you need to install before running the app:

- Python 3.8 or higher
- pip3

Check if you have Python installed:

```bash
python3 --version
```

Install the required libraries:

```bash
pip3 install rich dateparser
```

---

## Installing

A step by step guide to get the app running on your machine.

**1. Clone the repository**

```bash
git clone https://github.com/scheduler.git
```

**2. Navigate into the project folder**

```bash
cd scheduler
```

**3. Install dependencies**

```bash
pip3 install rich dateparser
```

**4. Run the app**

```bash
python3 main.py
```

You should see this:

```
📅  My Scheduler
Commands: add / list / delete / quit
Format:   add: Title | YYYY-MM-DD | HH:MM | mins
```

**5. Schedule your first event**

```
You: add: Team standup tomorrow at 9am for 30 mins
  > ✅ Scheduled 'Team Standup' on 2026-05-21T09:00
```

**6. View your schedule**

```
You: list
```

```
┌───┬──────────────┬────────────┬──────────┬──────────┐
│ # │ Title        │ Date       │ Time     │ Duration │
├───┼──────────────┼────────────┼──────────┼──────────┤
│ 1 │ Team Standup │ Thu May 21 │ 09:00 AM │ 30 mins  │
└───┴──────────────┴────────────┴──────────┴──────────┘
```

---

## Running the Tests

You can manually test the core features of the app by running these commands after launch.

### Conflict detection test

Schedule two overlapping events to test conflict detection and slot suggestions:

```
You: add: Lunch with client today at 12pm for 60 mins
You: add: Team sync today at 12:30pm for 45 mins
```

Expected output:

```
⚠️  Conflict with: Lunch With Client

Nearby free slots:
  1. Wednesday May 20 at 11:30 AM
  2. Wednesday May 20 at 01:00 PM
  3. Wednesday May 20 at 01:30 PM

Type 1, 2, or 3 to book.
```

### Natural language test

Test that the parser handles different phrasings:

```
You: add: Dentist tomorrow at 3pm for 1 hour
You: book: Client call Friday at 2pm for 45 mins
You: schedule: Lunch next Monday at noon for 30 mins
```

All three should schedule successfully.

### Edit test

Test that editing an existing event works:

```
You: list
You: edit 1
```

Press Enter to keep any field, or type a new value. Expected output after editing:

```
✅ Updated 'New Title' on 2026-05-21T10:00
```

---

## Deployment

This app runs locally in your terminal. To make it launchable from anywhere on your Mac, add an alias to your shell config:

```bash
echo 'alias scheduler="python3 ~/scheduler/main.py"' >> ~/.zshrc
source ~/.zshrc
```

Now you can launch it from any terminal window by typing:

```bash
scheduler
```

---

## Built With

* [Python](https://www.python.org/) - Core language
* [Rich](https://github.com/Textualize/rich) - Terminal UI and colored output
* [dateparser](https://dateparser.readthedocs.io/) - Natural language date parsing

---

## Versioning

* **v1.0** — Core app: add, list, delete, conflict detection, slot suggestions
* **v1.1** — Rich UI: colored output and formatted event table
* **v1.2** — Natural language input with dateparser
* **v1.3** — Startup reminders, today view, and edit command

---

## Authors

 Dagmawi Mengistu— Built this project from scratch in one week as a Python learning project

---

## Acknowledgments

* Built with guidance from Claude (Anthropic)
* Inspired by the need to learn Python by building something real and useful
* Thanks to the Rich and dateparser open source communities
