import rumps
import time
import subprocess
import shlex
import sqlite3
import os
from collections import OrderedDict

THINGS_SQLITE_PATH = "~/Library/Group Containers/JLMPQHK86H.com.culturedcode.ThingsMac/ThingsData-1UJ92/Things Database.thingsdatabase/main.sqlite"

DURATION_OPTIONS = [5, 10, 15, 20, 25, 30, 45, 60]

def get_today_tasks():
    tasks = []
    try:
        conn = sqlite3.connect(os.path.expanduser(THINGS_SQLITE_PATH))
        sql = """
            SELECT 
                TASK.title,
                TASK.uuid,
                PROJECT.title as project_name,
                AREA.title as area_name,
                TASK.todayIndex
            FROM TMTask as TASK
            LEFT OUTER JOIN TMTask PROJECT ON TASK.project = PROJECT.uuid
            LEFT OUTER JOIN TMArea AREA ON TASK.area = AREA.uuid
            WHERE TASK.trashed = 0 
                AND TASK.status = 0 
                AND TASK.type = 0
                AND TASK.start = 1
                AND TASK.startdate IS NOT NULL
            ORDER BY TASK.todayIndex
            LIMIT 50
        """
        for row in conn.execute(sql):
            tasks.append({
                'title': row[0],
                'uuid': row[1],
                'project': row[2],
                'area': row[3],
                'url': f"things:///show?id={row[1]}"
            })
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")
    return tasks


def group_tasks_by_project(tasks):
    grouped = OrderedDict()
    
    for task in tasks:
        if task['project']:
            group_name = f"📁 {task['project']}"
        elif task['area']:
            group_name = f"📂 {task['area']}"
        else:
            group_name = "📌 Inbox"
        
        if group_name not in grouped:
            grouped[group_name] = []
        grouped[group_name].append(task)
    
    return grouped


def complete_task(uuid):
    subprocess.call(shlex.split(f"open 'things:///update?id={uuid}&completed=true'"))


class TimerApp(object):
    def __init__(self, timer_interval=1):
        self.timer = rumps.Timer(self.on_tick, 1)
        self.timer.stop()
        self.timer.count = 0
        self.app = rumps.App("Things Tick", "✓")
        self.current_task = None
        self.tasks = []
        
        self.start_pause_button = rumps.MenuItem(
            title="▶️ Start Timer",
            callback=None,
            key="s",
        )
        self.stop_button = rumps.MenuItem(
            title="⏹️ Stop Timer", 
            callback=None
        )
        
        self.sync_button = rumps.MenuItem(
            title="🔄 Yenile",
            callback=lambda _: self.sync_tasks(),
            key="r"
        )
        
        self.build_menu()

    def build_menu(self):
        self.tasks = get_today_tasks()
        grouped = group_tasks_by_project(self.tasks)
        
        tasks_menu = rumps.MenuItem(f"📋 Bugün: {len(self.tasks)} görev")
        
        for group_name, group_tasks in grouped.items():
            project_menu = rumps.MenuItem(f"{group_name} ({len(group_tasks)})")
            
            task_items = []
            for task in group_tasks:
                display_title = task['title'][:45]
                if len(task['title']) > 45:
                    display_title += "..."
                
                task_submenu = rumps.MenuItem(title=display_title)
                
                duration_items = []
                for mins in DURATION_OPTIONS:
                    if mins == 60:
                        label = "1 saat"
                    else:
                        label = f"{mins} dk"
                    
                    duration_item = rumps.MenuItem(
                        title=f"▶️ {label}",
                        callback=lambda _, t=task, m=mins: self.start_task_with_duration(t, m)
                    )
                    duration_items.append(duration_item)
                
                open_item = rumps.MenuItem(
                    title="📱 Things'de aç",
                    callback=lambda _, t=task: subprocess.call(shlex.split(f"open '{t['url']}'"))
                )
                
                complete_item = rumps.MenuItem(
                    title="✅ Tamamlandı",
                    callback=lambda _, t=task: self.complete_and_refresh(t)
                )
                
                task_submenu.update(duration_items + [None, open_item, complete_item])
                task_items.append(task_submenu)
            
            project_menu.update(task_items)
            tasks_menu.update([project_menu])
        
        quick_start_menu = rumps.MenuItem("⚡ Hızlı Başlat")
        for mins in DURATION_OPTIONS:
            if mins == 60:
                label = "1 saat"
            else:
                label = f"{mins} dk"
            quick_item = rumps.MenuItem(
                title=f"▶️ {label}",
                callback=lambda _, m=mins: self.quick_start(m)
            )
            quick_start_menu.update([quick_item])
        
        self.app.menu.clear()
        self.app.menu = [
            self.start_pause_button,
            self.stop_button,
            None,
            tasks_menu,
            None,
            quick_start_menu,
            self.sync_button,
            None,
        ]

    def start_task_with_duration(self, task, minutes):
        self.current_task = task
        self.timer.count = 0
        self.timer.end = minutes * 60
        self.start_pause_button.title = "⏸️ Pause Timer"
        self.start_pause_button.set_callback(self.toggle_pause)
        self.stop_button.set_callback(self.stop_timer)
        self.timer.start()
        subprocess.call(shlex.split(f"open '{task['url']}'"))

    def quick_start(self, minutes):
        self.current_task = None
        self.timer.count = 0
        self.timer.end = minutes * 60
        self.start_pause_button.title = "⏸️ Pause Timer"
        self.start_pause_button.set_callback(self.toggle_pause)
        self.stop_button.set_callback(self.stop_timer)
        self.timer.start()

    def toggle_pause(self, sender):
        if self.timer.is_alive():
            sender.title = "⏯️ Continue Timer"
            self.timer.stop()
        else:
            sender.title = "⏸️ Pause Timer"
            self.timer.start()

    def sync_tasks(self):
        self.build_menu()

    def complete_and_refresh(self, task):
        complete_task(task['uuid'])
        time.sleep(0.5)
        self.sync_tasks()

    def run(self):
        self.app.run()

    def on_tick(self, sender):
        time_left = sender.end - sender.count
        mins = time_left // 60 if time_left >= 0 else time_left // 60 + 1
        secs = time_left % 60 if time_left >= 0 else (-1 * time_left) % 60
        
        if mins == 0 and time_left < 0:
            task_name = ""
            if self.current_task:
                task_name = self.current_task['title'][:30]
                subprocess.call(shlex.split(f"open '{self.current_task['url']}'"))
            
            rumps.notification(
                title="Things Tick ⏰",
                subtitle=task_name if task_name else "Süre doldu!",
                message="Tamamlandı mı işaretle veya devam et.",
            )
            self.stop_timer(sender)
        else:
            task_indicator = ""
            if self.current_task:
                task_indicator = f" • {self.current_task['title'][:15]}..."
            self.app.title = f"{mins:2d}:{secs:02d}{task_indicator}"
        
        sender.count += 1

    def stop_timer(self, sender=None):
        self.timer.stop()
        self.timer.count = 0
        self.app.title = "✓"
        self.stop_button.set_callback(None)
        self.start_pause_button.title = "▶️ Start Timer"
        self.start_pause_button.set_callback(None)
        self.current_task = None


if __name__ == "__main__":
    app = TimerApp(timer_interval=1)
    app.run()
