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
        self.base_width = 130
        self.base_height = 50
        self.base_font_size = 17
        self.warning_scale = 5
        self.menu_bg = '#333'
        self.menu_fg = 'white'
        self.menu_active_bg = '#555'
        self.root.geometry(f'{self.base_width}x{self.base_height}')

        self.total_seconds = 600
        self.warning_seconds = 30
        self.remaining = self.total_seconds
        self.is_running = True
        self.flash_mode = 'always'
        self.flash_mode_var = tk.StringVar(value=self.flash_mode)
        self.visual_size_mode = 'enlarge'
        self.visual_size_var = tk.StringVar(value=self.visual_size_mode)
        self.enlarged_position_mode = 'original'
        self.enlarged_position_var = tk.StringVar(value=self.enlarged_position_mode)
        self.flash_state = False
        self.trigger_flash_ticks = 0
        self.last_second = 0
        self.in_warning = False
        self.is_enlarged = False
        self.normal_position = None

        self._create_ui()
        self._bind_events()
        self._start_timer()

    def _create_ui(self):
        self.frame = tk.Frame(self.root, bg='#2b2b2b', bd=0, relief='flat')
        self.frame.pack(fill='both', expand=True)

        self.drag_x = 0
        self.drag_y = 0
        self.is_dragging = False

        self.timer_label = tk.Label(self.frame, text='00:00:00', font=('Consolas', self.base_font_size),
                                     bg='#2b2b2b', fg='white', cursor='fleur')
        self.timer_label.pack(fill='both', expand=True)

        self._create_context_menu()

    def _create_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0, bg=self.menu_bg, fg=self.menu_fg,
                                    activebackground=self.menu_active_bg, activeforeground=self.menu_fg,
                                    bd=0, font=('Arial', 10))

        self.context_menu.add_command(label='设置倒计时时长...', command=self._set_countdown_time)
        self.context_menu.add_command(label='设置高亮提示...', command=self._set_warning_time)

        self.flash_menu = tk.Menu(self.context_menu, tearoff=0, bg=self.menu_bg, fg=self.menu_fg,
                                  activebackground=self.menu_active_bg, activeforeground=self.menu_fg,
                                  bd=0, font=('Arial', 10))
        self.flash_menu.add_radiobutton(label='每秒闪烁', variable=self.flash_mode_var,
                                        value='always', command=lambda: self._set_flash_mode('always'),
                                        **self._radio_menu_style())
        self.flash_menu.add_radiobutton(label='触发时闪烁', variable=self.flash_mode_var,
                                        value='once', command=lambda: self._set_flash_mode('once'),
                                        **self._radio_menu_style())
        self.flash_menu.add_separator()
        self.flash_menu.add_radiobutton(label='正常大小', variable=self.visual_size_var,
                                        value='normal', command=self._set_visual_size_mode,
                                        **self._radio_menu_style())
        self.flash_menu.add_radiobutton(label='视觉增大', variable=self.visual_size_var,
                                        value='enlarge', command=self._set_visual_size_mode,
                                        **self._radio_menu_style())
        self.flash_menu.add_separator()
        for label, mode in [('原位置', 'original'), ('居中', 'center'), ('左上', 'top_left'),
                            ('右上', 'top_right'), ('左下', 'bottom_left'), ('右下', 'bottom_right')]:
            self.flash_menu.add_radiobutton(label=label, variable=self.enlarged_position_var,
                                            value=mode, command=self._set_enlarged_position_mode,
                                            **self._radio_menu_style())
        self.context_menu.add_cascade(label='高亮闪烁模式', menu=self.flash_menu)

        self.context_menu.add_separator()
        self.context_menu.add_command(label='重置', command=self._reset)
        self.context_menu.add_command(label='退出', command=self.root.destroy)

    def _radio_menu_style(self):
        return {
            'background': self.menu_bg,
            'foreground': self.menu_fg,
            'activebackground': self.menu_active_bg,
            'activeforeground': self.menu_fg,
            'selectcolor': self.menu_fg,
        }

    def _update_flash_menu_checkmarks(self):
        self.flash_mode_var.set(self.flash_mode)
        self.visual_size_var.set(self.visual_size_mode)
        self.enlarged_position_var.set(self.enlarged_position_mode)

    def _set_flash_mode(self, mode):
        self.flash_mode = mode
        self.flash_mode_var.set(mode)
        self.trigger_flash_ticks = 4 if self.in_warning and mode == 'once' else 0
        self._update_flash_menu_checkmarks()

    def _set_visual_size_mode(self):
        self.visual_size_mode = self.visual_size_var.get()
        self._update_display()

    def _set_enlarged_position_mode(self):
        self.enlarged_position_mode = self.enlarged_position_var.get()
        if self.is_enlarged:
            self._apply_visual_size(True, force=True)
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

    def _apply_visual_size(self, should_enlarge, force=False):
        if self.is_enlarged == should_enlarge and not force:
            return

        scale = self.warning_scale if should_enlarge else 1
        width = self.base_width * scale
        height = self.base_height * scale
        x, y = self._window_position(width, height, should_enlarge)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        self.is_enlarged = should_enlarge
        if not should_enlarge:
            self.normal_position = None

    def _window_position(self, width, height, should_enlarge):
        if not should_enlarge:
            return self.normal_position or (self.root.winfo_x(), self.root.winfo_y())

        if not self.is_enlarged:
            self.normal_position = (self.root.winfo_x(), self.root.winfo_y())

        if self.enlarged_position_mode == 'original':
            return self.normal_position or (self.root.winfo_x(), self.root.winfo_y())

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        positions = {
            'center': ((screen_width - width) // 2, (screen_height - height) // 2),
            'top_left': (0, 0),
            'top_right': (screen_width - width, 0),
            'bottom_left': (0, screen_height - height),
            'bottom_right': (screen_width - width, screen_height - height),
        }
        x, y = positions.get(self.enlarged_position_mode,
                             self.normal_position or (self.root.winfo_x(), self.root.winfo_y()))
        return max(0, x), max(0, y)

    def _timer_font(self):
        scale = self.warning_scale if self.is_enlarged else 1
        return ('Consolas', self.base_font_size * scale)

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

        if in_warning_zone and not self.in_warning and self.flash_mode == 'once':
            self.trigger_flash_ticks = 4
        elif not in_warning_zone:
            self.trigger_flash_ticks = 0

        self.in_warning = in_warning_zone
        self._apply_visual_size(in_warning_zone and self.visual_size_mode == 'enlarge')

        if self.remaining == 0:
            self.timer_label.config(text=time_str, fg='#ff4444', font=self._timer_font())
            self.root.attributes('-alpha', 0.9)
        elif in_warning_zone:
            self.root.attributes('-alpha', 0.9)
            if self.flash_mode == 'always' or self.trigger_flash_ticks > 0:
                self._flash_window()
            else:
                self.root.attributes('-alpha', 0.9)
            self.timer_label.config(text=time_str, fg='#ff4444', font=self._timer_font())
        else:
            self.timer_label.config(text=time_str, fg='white', font=self._timer_font())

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
            if self.flash_mode == 'once' and self.trigger_flash_ticks > 0:
                self.trigger_flash_ticks -= 1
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
