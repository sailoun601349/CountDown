# -*- coding: utf-8 -*-
"""
倒计时浮窗工具 - 仅显示时分秒，右键设置时长，高亮提示时红色显示
"""
import tkinter as tk
from tkinter import ttk
import time

class CountdownApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("倒计时")
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.9)
        self.root.overrideredirect(True)
        self.root.geometry('130x50')

        self.total_seconds = 600
        self.warning_seconds = 30
        self.remaining = self.total_seconds
        self.is_running = True
        self.flash_mode = 'always'
        self.flash_state = False
        self.last_second = 0
        self.in_warning = False

        self._create_ui()
        self._bind_events()
        self._start_timer()

    def _create_ui(self):
        self.frame = tk.Frame(self.root, bg='#2b2b2b', bd=0, relief='flat')
        self.frame.pack(fill='both', expand=True)

        self.drag_x = 0
        self.drag_y = 0
        self.is_dragging = False

        self.timer_label = tk.Label(self.frame, text='00:00:00', font=('Consolas', 17),
                                     bg='#2b2b2b', fg='white', cursor='fleur')
        self.timer_label.pack(fill='both', expand=True)

        self._create_context_menu()

    def _create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0, bg='#333', fg='white', bd=0, font=('Arial', 10))

        self.context_menu.add_command(label='设置倒计时时长...', command=self._set_countdown_time)
        self.context_menu.add_command(label='设置高亮提示...', command=self._set_warning_time)

        self.flash_menu = tk.Menu(self.context_menu, tearoff=0, bg='#333', fg='white', bd=0, font=('Arial', 10))
        self.flash_menu.add_command(label='√ 每秒闪烁', command=lambda: self._set_flash_mode('always'))
        self.flash_menu.add_command(label='√ 触发时闪烁', command=lambda: self._set_flash_mode('once'))
        self.context_menu.add_cascade(label='高亮闪烁模式', menu=self.flash_menu)

        self.context_menu.add_separator()
        self.context_menu.add_command(label='重置', command=self._reset)
        self.context_menu.add_command(label='退出', command=self.root.destroy)

    def _update_flash_menu_checkmarks(self):
        for i, (label, mode) in enumerate([('√ 每秒闪烁', 'always'), ('√ 触发时闪烁', 'once')]):
            self.flash_menu.entryconfig(i, label=('√' if self.flash_mode == mode else '  ') + label[1:])

    def _set_flash_mode(self, mode):
        self.flash_mode = mode
        self._update_flash_menu_checkmarks()

    def _bind_events(self):
        self.root.bind('<Button-3>', self._show_menu)
        self.root.bind('<Double-Button-1>', lambda e: self._reset())
        self.root.bind('<Leave>', lambda e: self._fade_out())
        self.root.bind('<Enter>', lambda e: self._fade_in())
        self.root.bind('<Button-1>', lambda e: self._start_drag(e))
        self.root.bind('<B1-Motion>', lambda e: self._drag(e))
        self.root.bind('<ButtonRelease-1>', lambda e: self._stop_drag(e))

    def _show_menu(self, e):
        self._update_flash_menu_checkmarks()
        self.context_menu.post(e.x_root, e.y_root)

    def _fade_out(self):
        if not self.in_warning:
            self.root.attributes('-alpha', 0.4)

    def _fade_in(self):
        self.root.attributes('-alpha', 0.9)

    def _flash_window(self):
        if self.in_warning and self.remaining > 0:
            if self.flash_state:
                self.root.attributes('-alpha', 0.9)
            else:
                self.root.attributes('-alpha', 0.4)

    def _start_drag(self, e):
        self.drag_x = e.x_root - self.root.winfo_x()
        self.drag_y = e.y_root - self.root.winfo_y()
        self.is_dragging = True

    def _drag(self, e):
        if self.is_dragging:
            x = e.x_root - self.drag_x
            y = e.y_root - self.drag_y
            self.root.geometry(f'+{x}+{y}')

    def _stop_drag(self, e):
        self.is_dragging = False

    def _format_time(self, seconds):
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        return f'{h:02d}:{m:02d}:{s:02d}'

    def _set_countdown_time(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('设置倒计时时长')
        dialog.attributes('-topmost', True)
        dialog.geometry('220x130')
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        tk.Label(dialog, text='设置倒计时时长', font=('Arial', 10)).pack(pady=6)

        input_frame = tk.Frame(dialog)
        input_frame.pack(pady=10)

        tk.Label(input_frame, text='时:').grid(row=0, column=0, padx=5)
        self.hour_entry = tk.Entry(input_frame, width=4, font=('Arial', 10))
        self.hour_entry.grid(row=0, column=1, padx=5)
        self.hour_entry.insert(0, '0')

        tk.Label(input_frame, text='分:').grid(row=0, column=2, padx=5)
        self.min_entry = tk.Entry(input_frame, width=4, font=('Arial', 10))
        self.min_entry.grid(row=0, column=3, padx=5)
        self.min_entry.insert(0, '10')

        tk.Label(input_frame, text='秒:').grid(row=0, column=4, padx=5)
        self.sec_entry = tk.Entry(input_frame, width=4, font=('Arial', 10))
        self.sec_entry.grid(row=0, column=5, padx=5)
        self.sec_entry.insert(0, '0')

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text='确定', font=('Arial', 9), width=6, command=lambda: self._apply_countdown(dialog)).pack(side='left', padx=3)
        tk.Button(btn_frame, text='取消', font=('Arial', 9), width=6, command=dialog.destroy).pack(side='left', padx=3)

    def _apply_countdown(self, dialog):
        try:
            h = int(self.hour_entry.get() or 0)
            m = int(self.min_entry.get() or 0)
            s = int(self.sec_entry.get() or 0)
            total = h * 3600 + m * 60 + s
            if total > 0:
                self.total_seconds = total
                self.remaining = total
                self.is_running = True
                self._update_display()
        except:
            pass
        dialog.destroy()

    def _set_warning_time(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('设置高亮提示')
        dialog.attributes('-topmost', True)
        dialog.geometry('220x130')
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        tk.Label(dialog, text='设置高亮提示时间', font=('Arial', 10)).pack(pady=6)

        input_frame = tk.Frame(dialog)
        input_frame.pack(pady=10)

        tk.Label(input_frame, text='分:').grid(row=0, column=0, padx=5)
        self.warn_min_entry = tk.Entry(input_frame, width=4, font=('Arial', 10))
        self.warn_min_entry.grid(row=0, column=1, padx=5)
        self.warn_min_entry.insert(0, '0')

        tk.Label(input_frame, text='秒:').grid(row=0, column=2, padx=5)
        self.warn_sec_entry = tk.Entry(input_frame, width=4, font=('Arial', 10))
        self.warn_sec_entry.grid(row=0, column=3, padx=5)
        self.warn_sec_entry.insert(0, '30')

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text='确定', font=('Arial', 9), width=6, command=lambda: self._apply_warning(dialog)).pack(side='left', padx=3)
        tk.Button(btn_frame, text='取消', font=('Arial', 9), width=6, command=dialog.destroy).pack(side='left', padx=3)

    def _apply_warning(self, dialog):
        try:
            m = int(self.warn_min_entry.get() or 0)
            s = int(self.warn_sec_entry.get() or 0)
            total = m * 60 + s
            if total >= 0:
                self.warning_seconds = total
                self._update_display()
        except:
            pass
        dialog.destroy()

    def _reset(self):
        self.remaining = self.total_seconds
        self.is_running = True
        self.flash_state = False
        self.in_warning = False
        self._update_display()

    def _update_display(self):
        time_str = self._format_time(self.remaining)

        in_warning_zone = (self.remaining <= self.warning_seconds and
                          self.remaining > 0 and
                          self.warning_seconds > 0)

        self.in_warning = in_warning_zone

        if self.remaining == 0:
            self.timer_label.config(text=time_str, fg='#ff4444', font=('Consolas', 17))
            self.root.attributes('-alpha', 0.9)
        elif in_warning_zone:
            self.root.attributes('-alpha', 0.9)
            if self.flash_mode == 'always':
                self._flash_window()
            else:
                if self.flash_state:
                    self._flash_window()
                else:
                    self.root.attributes('-alpha', 0.9)
            self.timer_label.config(text=time_str, fg='#ff4444', font=('Consolas', 17))
        else:
            self.timer_label.config(text=time_str, fg='white', font=('Consolas', 17))

    def _tick(self):
        if self.is_running and self.remaining > 0:
            self.remaining -= 1
            if self.remaining == 0:
                self.is_running = False
                self.in_warning = False
        self._update_display()
        self.root.after(1000, self._tick)

    def _flash_tick(self):
        if self.in_warning and self.remaining > 0:
            self.flash_state = not self.flash_state
            self._update_display()
        self.root.after(500, self._flash_tick)

    def _start_timer(self):
        self._update_display()
        self._tick()
        self._flash_tick()

    def run(self):
        self.root.mainloop()

if __name__ == '__main__':
    app = CountdownApp()
    app.run()
