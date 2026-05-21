import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
import sys
from datetime import datetime

# 文件路径
BASE_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))
DATA_FILE = os.path.join(BASE_DIR, "reminders_v6.json")

class ColorfulReminder:
    def __init__(self, root):
        self.root = root
        self.root.title("桌面长效提醒")
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.95)
        self.root.geometry("450x600+50+50") 

        self.main_font = ("微软雅黑", 14)
        self.bold_font = ("微软雅黑", 14, "bold")

        # --- 1. 事项输入 ---
        tk.Label(root, text="📌 提醒内容", font=self.bold_font).pack(pady=(10, 0))
        self.entry = tk.Entry(root, font=self.main_font) 
        self.entry.pack(pady=5, padx=15, fill=tk.X)

        # --- 2. 时间选择 ---
        tk.Label(root, text="⏰ 提醒时间 (格式: 2026-03-25)", font=self.bold_font).pack(pady=(5, 0))
        
        time_frame = tk.Frame(root)
        time_frame.pack(pady=5)
        
        # 默认显示当前日期
        today_str = datetime.now().strftime("%Y-%m-%d")
        self.date_entry = tk.Entry(time_frame, font=self.main_font, width=12)
        self.date_entry.insert(0, today_str)
        self.date_entry.pack(side=tk.LEFT, padx=5)

        # 小时
        self.hour_var = tk.StringVar(value=datetime.now().strftime("%H"))
        self.hour_cb = ttk.Combobox(time_frame, textvariable=self.hour_var, width=3, state="readonly", font=self.main_font)
        self.hour_cb['values'] = [f"{i:02d}" for i in range(24)]
        self.hour_cb.pack(side=tk.LEFT, padx=2)
        
        # 分钟
        self.min_var = tk.StringVar(value=datetime.now().strftime("%M"))
        self.min_cb = ttk.Combobox(time_frame, textvariable=self.min_var, width=3, state="readonly", font=self.main_font)
        self.min_cb['values'] = [f"{i:02d}" for i in range(60)]
        self.min_cb.pack(side=tk.LEFT, padx=2)

        # --- 3. 按钮 ---
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="添加提醒", command=self.add_task, bg="#4CAF50", fg="white", font=self.main_font, width=8).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="删除选中", command=self.delete_task, bg="#9E9E9E", fg="white", font=self.main_font, width=8).pack(side=tk.LEFT, padx=10)

        # --- 4. 列表展示 ---
        list_frame = tk.Frame(root)
        list_frame.pack(pady=5, padx=15, fill=tk.BOTH, expand=True)
        
        self.scrollbar = tk.Scrollbar(list_frame)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.task_list = tk.Listbox(root, font=self.main_font, selectmode=tk.SINGLE, yscrollcommand=self.scrollbar.set)
        self.task_list.pack(in_=list_frame, side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.config(command=self.task_list.yview)

        self.load_data()
        self.check_loop()

    def sort_and_refresh(self):
        """排序并刷新列表颜色"""
        items = list(self.task_list.get(0, tk.END))
        
        def get_time(item_str):
            try:
                # 处理已提醒的事项和普通事项的时间提取
                clean_str = item_str.replace("✅ 已提醒 ", "")
                time_part = clean_str.split(" | ")[0]
                return datetime.strptime(time_part, "%Y-%m-%d %H:%M")
            except:
                return datetime.max

        # 排序
        sorted_items = sorted(items, key=get_time)
        
        self.task_list.delete(0, tk.END)
        now = datetime.now()

        for index, item in enumerate(sorted_items):
            self.task_list.insert(tk.END, item)
            
            # 颜色逻辑：
            # 1. 如果包含 ✅，设为灰色
            if "✅" in item:
                self.task_list.itemconfig(index, fg="gray")
            else:
                # 2. 如果时间早于现在，设为红色
                try:
                    time_part = item.split(" | ")[0]
                    item_time = datetime.strptime(time_part, "%Y-%m-%d %H:%M")
                    if item_time < now:
                        self.task_list.itemconfig(index, fg="red")
                    else:
                        self.task_list.itemconfig(index, fg="black")
                except:
                    pass

    def add_task(self):
        content = self.entry.get().strip()
        date_str = self.date_entry.get().strip()
        if not content: return

        try:
            final_time_str = f"{date_str} {self.hour_var.get()}:{self.min_var.get()}"
            datetime.strptime(final_time_str, "%Y-%m-%d %H:%M")
            
            self.task_list.insert(tk.END, f"{final_time_str} | {content}")
            self.entry.delete(0, tk.END)
            
            self.sort_and_refresh()
            self.save_data()
        except ValueError:
            messagebox.showerror("格式错误", "日期请按 2026-03-25 格式输入")

    def check_loop(self):
        """后台检查：弹出提醒并更新颜色状态"""
        now = datetime.now()
        now_str = now.strftime("%Y-%m-%d %H:%M")
        items = self.task_list.get(0, tk.END)
        
        need_refresh = False
        for i, item in enumerate(items):
            if "✅" not in item:
                try:
                    time_part = item.split(" | ")[0]
                    # 到点弹窗
                    if time_part == now_str:
                        content = item.split(" | ")[-1].strip()
                        messagebox.showinfo("⏰ 提醒", f"该做这件事啦：\n{content}")
                        self.task_list.delete(i)
                        self.task_list.insert(i, f"✅ 已提醒 {item}")
                        need_refresh = True
                except:
                    pass
        
        # 无论是否有新提醒，都定期刷新一次颜色（防止时间自然流逝导致过期）
        self.sort_and_refresh()
        
        if need_refresh:
            self.save_data()
        
        # 每 30 秒自动检查/刷新一次
        self.root.after(30000, self.check_loop)

    def delete_task(self):
        try:
            idx = self.task_list.curselection()[0]
            self.task_list.delete(idx)
            self.save_data()
        except: pass

    def save_data(self):
        tasks = list(self.task_list.get(0, tk.END))
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    for t in json.load(f): self.task_list.insert(tk.END, t)
                self.sort_and_refresh()
            except: pass

if __name__ == "__main__":
    app_root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    app = ColorfulReminder(app_root)
    app_root.mainloop()