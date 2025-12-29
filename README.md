# Things Tick

macOS menu bar app for timeboxing with Things 3 integration.

![Screenshot](thingsTick.png)

## Features

- View all "Today" tasks from Things 3 grouped by project
- Start timer with one click - select task and duration together
- Quick start timer without selecting a task
- Mark tasks as completed directly from menu bar
- Open tasks in Things 3
- Desktop notifications when timer ends

## Installation

### Requirements

- macOS
- Python 3.10+
- Things 3

### Install Dependencies

```bash
make install
```

### Build & Run

```bash
make run
```

This will build the app and copy it to `/Applications/Things Tick.app`

### Development Mode

```bash
make dev
```

## Usage

1. Click the icon in the menu bar
2. Navigate to your task under "📋 Today: X görev"
3. Click on a duration (5 dk, 10 dk, etc.) to start the timer
4. Timer shows in menu bar with task name
5. Get notified when time is up

## Menu Structure

```
🥊
├── ▶️ Start Timer
├── ⏹️ Stop Timer
├── ─────────────
├── 📋 Bugün: X görev
│   ├── 📁 Project Name (3)
│   │   └── Task → ▶️ 5dk / 10dk / ... / ✅ Done
│   └── 📂 Area Name (2)
│       └── Task → ...
├── ─────────────
├── ⚡ Hızlı Başlat
└── 🔄 Yenile (⌘R)
```

## Configuration

Edit `THINGS_SQLITE_PATH` in `main.py` if your Things 3 database is in a different location.

## License

MIT
