import tkinter as tk
import random
import time
import os
from PIL import Image, ImageTk, ImageSequence
import threading
import sys
import psutil
import platform


class DesktopPet:
    def __init__(self):
        # 首先初始化 running 属性
        self.running = True

        # 创建主窗口
        self.root = tk.Tk()

        # 设置窗口属性
        self.root.overrideredirect(True)  # 无边框
        self.root.attributes('-topmost', True)  # 始终置顶
        self.root.attributes('-transparentcolor', 'white')  # 设置白色为透明色

        # 尝试在Windows系统上改善字体渲染
        if platform.system() == "Windows":
            try:
                # 启用ClearType字体平滑
                from ctypes import windll
                windll.shcore.SetProcessDpiAwareness(1)
            except:
                pass

        # 宠物状态
        self.hunger = 100
        self.happiness = 100
        self.energy = 100
        self.state = "normal"  # normal, hungry, unhappy, happy, sleeping
        self.is_dragging = False  # 拖动状态标志
        self.drag_start_x = 0  # 拖动起始位置X
        self.drag_start_y = 0  # 拖动起始位置Y

        # 宠物个性化设置
        self.pet_name = "胡大王"  # 默认宠物名字

        # 宠物位置和移动
        self.x = random.randint(100, 500)
        self.y = random.randint(100, 400)
        self.dx = random.choice([-2, -1, 1, 2])
        self.dy = random.choice([-2, -1, 1, 2])

        # 待办事项相关
        self.todo_items = []  # 存储待办事项
        self.todo_visible = False  # 待办事项是否可见
        self.has_todo_reminder = False  # 是否有待办事项提醒

        # 系统状态相关
        self.system_stats_visible = False  # 系统状态是否 visible

        # 运动提醒相关
        self.exercise_reminder_enabled = False  # 运动提醒是否开启
        self.exercise_interval = 30  # 默认30分钟提醒一次
        self.last_exercise_time = time.time()  # 上次运动提醒时间

        # 学习模式相关
        self.study_mode_enabled = False  # 学习模式是否开启
        self.study_start_time = 0  # 学习开始时间
        self.total_study_time = 0  # 总学习时间（秒）
        self.study_session_active = False  # 当前是否有活跃的学习会话
        self.study_break_interval = 25  # 学习提醒间隔（分钟）
        self.last_study_break_time = 0  # 上次学习休息提醒时间

        # 状态计时器
        self.state_timer = 0
        self.state_duration = random.randint(200, 500)

        # 创建主容器
        self.main_frame = tk.Frame(self.root, bg='white')
        self.main_frame.pack()

        # 创建对话框容器
        self.dialog_frame = tk.Frame(self.main_frame, bg='white')
        self.dialog_frame.pack()

        # 创建提示文本标签 - 使用更清晰的字体设置
        self.tip_label = tk.Label(
            self.dialog_frame,
            text="",
            bg='#FFFACD',  # 亮黄色背景
            font=('Microsoft YaHei', 11, 'bold'),  # 使用微软雅黑字体，稍微减小字号但增加粗体
            fg='#000000',  # 纯黑色
            relief=tk.RAISED,
            bd=3,
            wraplength=200,
            justify=tk.CENTER,
            padx=15,
            pady=10
        )
        self.tip_label.pack(padx=5, pady=5)

        # 创建标签用于显示GIF
        self.label = tk.Label(self.main_frame, bg='white')
        self.label.pack(padx=5, pady=5)

        # 创建待办事项标签 - 优化字体设置
        self.todo_label = tk.Label(
            self.main_frame,
            text="",
            bg='lightyellow',
            font=('Microsoft YaHei', 9),  # 使用微软雅黑
            fg='#000000',  # 纯黑色
            wraplength=180,
            justify=tk.LEFT,
            relief=tk.RAISED,
            bd=2,
            padx=10,
            pady=5
        )

        # 创建系统状态标签 - 优化字体设置
        self.system_label = tk.Label(
            self.main_frame,
            text="",
            bg='lightcyan',
            font=('Microsoft YaHei', 8),  # 使用微软雅黑
            fg='#000000',  # 纯黑色
            wraplength=180,
            justify=tk.LEFT,
            relief=tk.RAISED,
            bd=2,
            padx=10,
            pady=5
        )

        # 创建学习状态标签 - 优化字体设置
        self.study_label = tk.Label(
            self.main_frame,
            text="",
            bg='lightgreen',
            font=('Microsoft YaHei', 8),  # 使用微软雅黑
            fg='#000000',  # 纯黑色
            wraplength=180,
            justify=tk.LEFT,
            relief=tk.RAISED,
            bd=2,
            padx=10,
            pady=5
        )

        # 初始隐藏对话框
        self.dialog_frame.pack_forget()

        # 加载GIF图像
        self.load_gifs()

        # 设置窗口位置
        self.root.geometry(f"+{self.x}+{self.y}")

        # 绑定事件到整个窗口
        self.root.bind("<Button-1>", self.start_drag)  # 开始拖动
        self.root.bind("<B1-Motion>", self.on_drag)  # 拖动中
        self.root.bind("<ButtonRelease-1>", self.on_release)  # 释放鼠标
        self.root.bind("<Button-3>", self.on_right_click)  # 右键点击

        # 测试提示文本
        self.root.after(1000, lambda: self.show_tip("欢迎使用桌面宠物！", 3000))

        # 开始更新循环
        self.update()

        # 开始状态更新线程
        self.status_thread = threading.Thread(target=self.update_status, daemon=True)
        self.status_thread.start()

        # 开始系统状态更新线程
        self.system_thread = threading.Thread(target=self.update_system_stats, daemon=True)
        self.system_thread.start()

        # 开始运动提醒线程
        self.exercise_thread = threading.Thread(target=self.check_exercise_reminder, daemon=True)
        self.exercise_thread.start()

        # 开始学习模式线程
        self.study_thread = threading.Thread(target=self.check_study_mode, daemon=True)
        self.study_thread.start()

    def load_gifs(self):
        # 每个状态有多个GIF文件
        self.gifs = {
            "normal": [
                self.load_gif("gif2/normal1.gif"),
                self.load_gif("gif2/normal2.gif"),
                self.load_gif("gif2/normal3.gif"),
            ],
            "hungry": [
                self.load_gif("gif2/e1.gif"),
                self.load_gif("gif2/e2.gif"),
                self.load_gif("gif2/e3.gif")
            ],
            "unhappy": [
                self.load_gif("gif2/sad1.gif"),
                self.load_gif("gif2/sad3.gif"),
            ],
            "happy": [
                self.load_gif("gif2/happy1.gif"),
                self.load_gif("gif2/happy2.gif"),
                self.load_gif("gif2/happy4.gif"),
                self.load_gif("gif2/happy5.gif"),
                self.load_gif("gif2/happy6.gif"),
                self.load_gif("gif2/happy7.gif"),
            ],
            "sleeping": [
                self.load_gif("gif2/sleep1.gif"),
                self.load_gif("gif2/sleep2.gif"),
            ],
            "lashi": [
                self.load_gif("gif2/lashi.gif"),
            ],
            "reminder": [
                self.load_gif("gif2/love.gif"),  # 使用love表情作为提醒动画
                self.load_gif("gif2/love1.gif"),
            ],
            "yundong": [
                self.load_gif("gif2/yundong1.gif"),
                self.load_gif("gif2/yundong2.gif"),
            ],
            "studying": [
                self.load_gif("gif2/normal1.gif"),  # 使用正常状态GIF作为学习状态
                self.load_gif("gif2/normal2.gif"),
            ]
        }

        # 设置当前GIF
        self.current_state = "normal"
        self.current_gifs = self.gifs["normal"]
        self.current_gif = random.choice(self.current_gifs)
        self.frames = self.current_gif["frames"]
        self.frame_index = 0
        self.update_gif()

    def load_gif(self, filename):
        # 加载GIF文件并分解为帧
        try:
            gif = Image.open(filename)
            frames = []
            for frame in ImageSequence.Iterator(gif):
                # 保持RGBA模式以保留透明信息
                if frame.mode != 'RGBA':
                    frame = frame.convert('RGBA')
                photo = ImageTk.PhotoImage(frame)
                frames.append(photo)
            return {"frames": frames, "delay": gif.info.get('duration', 100)}
        except FileNotFoundError:
            # 如果找不到GIF文件，创建一个简单的替代图像
            print(f"警告: 找不到 {filename}，使用默认图像")
            return self.create_default_gif()
        except Exception as e:
            print(f"加载GIF时出错 {filename}: {e}")
            return self.create_default_gif()

    def create_default_gif(self):
        # 创建一个简单的彩色矩形作为默认图像 - 使用RGBA模式
        frames = []
        for i in range(5):
            img = Image.new('RGBA', (100, 100), (random.randint(0, 255),
                                                 random.randint(0, 255),
                                                 random.randint(0, 255), 255))
            photo = ImageTk.PhotoImage(img)
            frames.append(photo)
        return {"frames": frames, "delay": 200}

    def update_gif(self):
        # 更新GIF帧
        if self.frames and self.running:
            try:
                self.label.configure(image=self.frames[self.frame_index])
                self.frame_index = (self.frame_index + 1) % len(self.frames)
                self.root.after(self.current_gif["delay"], self.update_gif)
            except Exception as e:
                print(f"更新GIF时出错: {e}")
                if self.running:
                    self.root.after(100, self.update_gif)

    def update_status(self):
        # 在后台线程中更新宠物状态
        while self.running:
            try:
                time.sleep(1)  # 每秒更新一次

                # 减少状态值
                self.hunger = max(0, self.hunger - random.uniform(0.1, 0.3))
                self.happiness = max(0, self.happiness - random.uniform(0.2, 0.3))
                self.energy = max(0, self.energy - random.uniform(0.1, 0.2))

                # 如果处于运动状态，饥饿值减少加快
                if self.state == "yundong":
                    self.hunger = max(0, self.hunger - random.uniform(0.5, 1.0))
                    self.energy = max(0, self.energy - random.uniform(0.3, 0.6))

                # 如果处于学习状态，能量值减少加快，但快乐度下降减慢
                if self.state == "studying":
                    self.energy = max(0, self.energy - random.uniform(0.2, 0.4))
                    self.happiness = max(0, self.happiness - random.uniform(0.1, 0.2))

                # 根据状态值更新宠物状态
                old_state = self.state

                # 如果有待办事项提醒，显示提醒动画
                if self.has_todo_reminder and self.todo_items:
                    self.state = "reminder"
                # 如果当前状态是运动状态，我们不做任何状态改变，保持运动状态
                elif self.state == "yundong":
                    pass  # 保持运动状态，直到定时器触发恢复
                # 如果当前状态是学习状态，我们不做任何状态改变，保持学习状态
                elif self.state == "studying":
                    pass  # 保持学习状态，直到用户手动结束
                # 特定状态判断，确保只有特定条件满足时才切换状态
                elif self.energy < 20:
                    self.state = "sleeping"
                elif self.hunger < 30:
                    self.state = "hungry"
                elif self.happiness < 30:
                    self.state = "unhappy"
                elif self.happiness > 80:
                    self.state = "happy"
                else:
                    self.state = "normal"  # 默认状态

                # 如果状态改变，更新GIF
                if old_state != self.state:
                    self.change_gif(self.state)

                # 随机切换同一状态下的不同GIF
                if random.random() < 0.01 and len(self.gifs[self.state]) > 1:
                    self.change_gif(self.state, same_state=True)

            except Exception as e:
                print(f"更新状态时出错: {e}")
                if not self.running:
                    break

    def update_system_stats(self):
        # 在后台线程中更新系统状态
        while self.running:
            try:
                time.sleep(2)  # 每2秒更新一次

                # 获取CPU使用率
                cpu_percent = psutil.cpu_percent(interval=0.1)

                # 获取内存使用率
                memory = psutil.virtual_memory()
                memory_percent = memory.percent

                # 获取电池信息（移除图标）
                try:
                    battery = psutil.sensors_battery()
                    if battery:
                        battery_percent = int(battery.percent)
                        if battery.power_plugged:
                            battery_info = f"充电中: {battery_percent}%"
                        else:
                            battery_info = f"电池: {battery_percent}%"
                except Exception as e:
                    print(f"获取电池信息出错: {e}")
                    battery_info = "电池: 不可用"

                # 获取系统信息
                system_info = f"CPU: {cpu_percent:.1f}%\n内存: {memory_percent:.1f}%\n{battery_info}"

                # 更新系统状态标签
                if hasattr(self, 'system_label') and self.system_stats_visible:
                    self.root.after(0, lambda: self.system_label.config(text=system_info))

            except Exception as e:
                print(f"更新系统状态时出错: {e}")
                if not self.running:
                    break

    def check_exercise_reminder(self):
        # 运动提醒线程
        while self.running:
            try:
                time.sleep(60)  # 每分钟检查一次

                if self.exercise_reminder_enabled:
                    current_time = time.time()
                    elapsed_minutes = (current_time - self.last_exercise_time) / 60

                    if elapsed_minutes >= self.exercise_interval:
                        # 触发运动提醒
                        self.root.after(0, self.trigger_exercise_reminder)
                        self.last_exercise_time = current_time

            except Exception as e:
                print(f"运动提醒检查出错: {e}")
                if not self.running:
                    break

    def check_study_mode(self):
        # 学习模式检查线程
        while self.running:
            try:
                time.sleep(60)  # 每分钟检查一次

                if self.study_mode_enabled and self.study_session_active:
                    current_time = time.time()
                    elapsed_minutes = (current_time - self.last_study_break_time) / 60

                    # 检查是否需要学习休息提醒
                    if elapsed_minutes >= self.study_break_interval:
                        self.root.after(0, self.trigger_study_break_reminder)
                        self.last_study_break_time = current_time

                    # 更新学习时间显示
                    self.update_study_display()

            except Exception as e:
                print(f"学习模式检查出错: {e}")
                if not self.running:
                    break

    def trigger_exercise_reminder(self):
        # 触发运动提醒
        exercise_tips = [
            f"已经坐了{self.exercise_interval}分钟了，快起来和本王一起运动！",
            f"{self.exercise_interval}分钟没动了！\n注意你的脖子！！！人类！",
            f"再看电脑，你的眼睛不要了吗？"
        ]
        tip_text = random.choice(exercise_tips)
        self.show_tip(tip_text, 15000)
        self.state = "yundong"  # 设置状态为运动
        self.change_gif("yundong")  # 切换到运动GIF
        # 15秒后恢复原状态
        self.root.after(15000, self.restore_state_after_exercise)

    def trigger_study_break_reminder(self):
        # 触发学习休息提醒
        break_tips = [
            f"已经学习了{self.study_break_interval}分钟，休息一下吧！",
            f"学习{self.study_break_interval}分钟了，让眼睛休息一下！",
            f"专注学习{self.study_break_interval}分钟了，起来活动一下吧！"
        ]
        tip_text = random.choice(break_tips)
        self.show_tip(tip_text, 10000)
        # 切换到提醒状态
        self.state = "reminder"
        self.change_gif("reminder")
        # 10秒后恢复学习状态
        self.root.after(10000, self.restore_state_after_study_break)

    def restore_state_after_exercise(self):
        # 运动提醒后恢复状态
        if self.happiness > 80:
            self.state = "happy"
        else:
            self.state = "normal"
        self.change_gif(self.state)

    def restore_state_after_study_break(self):
        # 学习休息提醒后恢复学习状态
        if self.study_mode_enabled and self.study_session_active:
            self.state = "studying"
            self.change_gif("studying")

    def change_gif(self, state, same_state=False):
        # 更改显示的GIF
        if not same_state:
            self.current_state = state
            self.current_gifs = self.gifs[state]

        # 随机选择一个新的GIF
        new_gif = random.choice(self.current_gifs)

        # 如果新GIF与当前GIF不同，则切换
        if new_gif != self.current_gif:
            self.current_gif = new_gif
            self.frames = self.current_gif["frames"]
            self.frame_index = 0

    def update(self):
        # 更新宠物位置（如果不是被拖动状态）
        if self.running:
            try:
                if not self.is_dragging and self.state != "sleeping" and self.state != "studying":
                    # 随机改变方向
                    if random.random() < 0.02:
                        self.dx = random.choice([-2, -1, 1, 2])
                        self.dy = random.choice([-2, -1, 1, 2])

                    # 移动宠物
                    self.x += self.dx
                    self.y += self.dy

                    # 获取屏幕尺寸
                    screen_width = self.root.winfo_screenwidth()
                    screen_height = self.root.winfo_screenheight()

                    # 获取窗口实际尺寸
                    self.root.update()  # 确保窗口尺寸已更新
                    window_width = self.root.winfo_width()
                    window_height = self.root.winfo_height()

                    # 边界检查 - 确保宠物完全在屏幕内
                    if self.x < 0:
                        self.x = 0
                        self.dx = -self.dx
                    elif self.x > screen_width - window_width:
                        self.x = screen_width - window_width
                        self.dx = -self.dx

                    if self.y < 0:
                        self.y = 0
                        self.dy = -self.dy
                    elif self.y > screen_height - window_height:
                        self.y = screen_height - window_height
                        self.dy = -self.dy

                    # 更新窗口位置
                    self.root.geometry(f"+{int(self.x)}+{int(self.y)}")

                # 更新待办事项显示
                self.update_todo_display()

                # 更新系统状态显示
                self.update_system_display()

                # 更新学习状态显示
                self.update_study_display()

                # 继续更新循环
                if self.running:
                    self.root.after(50, self.update)
            except Exception as e:
                print(f"更新位置时出错: {e}")
                if self.running:
                    self.root.after(50, self.update)

    def update_todo_display(self):
        # 更新待办事项显示
        try:
            if self.todo_visible and self.todo_items:
                todo_text = "待办事项:\n"
                for i, item in enumerate(self.todo_items):
                    todo_text += f"{i + 1}. {item}\n"
                self.todo_label.config(text=todo_text)
                self.todo_label.pack(padx=5, pady=5)
            else:
                self.todo_label.pack_forget()
        except Exception as e:
            print(f"更新待办事项显示时出错: {e}")

    def update_system_display(self):
        # 更新系统状态显示
        try:
            if self.system_stats_visible:
                self.system_label.pack(padx=5, pady=5)
            else:
                self.system_label.pack_forget()
        except Exception as e:
            print(f"更新系统状态显示时出错: {e}")

    def update_study_display(self):
        # 更新学习状态显示
        try:
            if self.study_mode_enabled and self.study_session_active:
                # 计算当前学习会话的时间
                current_session_time = time.time() - self.study_start_time
                total_time = self.total_study_time + current_session_time

                # 格式化时间显示
                total_minutes = int(total_time / 60)
                current_minutes = int(current_session_time / 60)

                study_text = f"学习模式已进行:\n{current_minutes}分钟\n\n总学习时间:\n{total_minutes}分钟"
                self.study_label.config(text=study_text)
                self.study_label.pack(padx=5, pady=5)
            else:
                self.study_label.pack_forget()
        except Exception as e:
            print(f"更新学习状态显示时出错: {e}")

    def show_tip(self, text, duration=2000):
        # 在宠物头上显示提示文本
        try:
            print(f"显示提示: {text}")  # 调试信息
            self.tip_label.config(text=text)

            # 根据状态改变背景色
            if "用膳" in text or "饥饿" in text:
                self.tip_label.config(bg='#FFB6C1')  # 浅红色背景
            elif "玩" in text or "游戏胜利" in text or "心情大好" in text:
                self.tip_label.config(bg='#E6E6FA')  # 浅紫色背景
            elif "待办" in text or "提醒" in text:
                self.tip_label.config(bg='#FFFACD')  # 浅黄色背景
            elif "运动" in text:
                self.tip_label.config(bg='#ADD8E6')  # 浅蓝色背景
            elif "学习" in text:
                self.tip_label.config(bg='#D3D3D3')  # 浅灰色背景
            else:
                self.tip_label.config(bg='#FFDAB9')  # 淡橙色背景

            # 显示对话框框架
            self.dialog_frame.pack(before=self.label, padx=5, pady=5)

            # 强制更新界面
            self.root.update()

            # 定时隐藏提示
            if self.running:
                self.root.after(duration, self.hide_tip)
        except Exception as e:
            print(f"显示提示时出错: {e}")

    def hide_tip(self):
        # 隐藏提示文本
        try:
            self.dialog_frame.pack_forget()
        except Exception as e:
            print(f"隐藏提示时出错: {e}")

    def start_drag(self, event):
        # 开始拖动 - 记录起始位置
        try:
            self.is_dragging = True
            self.drag_start_x = event.x_root
            self.drag_start_y = event.y_root

            # 记录当前窗口位置
            self.window_start_x = self.root.winfo_x()
            self.window_start_y = self.root.winfo_y()

        except Exception as e:
            print(f"开始拖动时出错: {e}")

    def on_drag(self, event):
        # 拖动宠物 - 使用绝对坐标修复拖动问题
        try:
            if not self.is_dragging:
                return

            # 计算鼠标移动的偏移量（使用绝对坐标）
            delta_x = event.x_root - self.drag_start_x
            delta_y = event.y_root - self.drag_start_y

            # 计算新位置（基于窗口起始位置）
            new_x = self.window_start_x + delta_x
            new_y = self.window_start_y + delta_y

            # 获取屏幕尺寸
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()

            # 获取窗口实际尺寸
            self.root.update()  # 确保窗口尺寸已更新
            window_width = self.root.winfo_width()
            window_height = self.root.winfo_height()

            # 确保拖动时不会超出屏幕边界
            new_x = max(0, min(new_x, screen_width - window_width))
            new_y = max(0, min(new_y, screen_height - window_height))

            # 更新位置
            self.x = new_x
            self.y = new_y
            self.root.geometry(f"+{int(self.x)}+{int(self.y)}")

        except Exception as e:
            print(f"拖动事件出错: {e}")

    def on_release(self, event):
        # 释放鼠标按钮
        self.is_dragging = False

        # 如果不是在拖动过程中释放，则认为是点击
        if not hasattr(self, 'drag_start_x') or abs(event.x_root - self.drag_start_x) < 5 and abs(
                event.y_root - self.drag_start_y) < 5:
            self.on_click(event)

    def on_click(self, event):
        # 左键点击 - 与宠物互动
        try:
            self.happiness = min(100, self.happiness + 5)

            # 如果宠物饿了，点击不会增加快乐度
            if self.hunger < 50:
                self.show_tip("快伺候本王用膳！")
            else:
                self.show_tip("和本王玩是你的荣耀！")

            # 短暂显示快乐状态
            self.change_gif("happy")
            if self.running:
                self.root.after(3000, lambda: self.change_gif(self.state))
        except Exception as e:
            print(f"点击事件出错: {e}")

    def on_right_click(self, event):
        # 右键点击 - 显示菜单
        try:
            menu = tk.Menu(self.root, tearoff=0, font=('Microsoft YaHei', 9))  # 优化菜单字体

            # 添加状态信息
            status_info = f"{self.pet_name} - 当前状态: {self.state}"
            hunger_info = f"饥饿度: {int(self.hunger)}"
            happiness_info = f"快乐度: {int(self.happiness)}"
            energy_info = f"能量: {int(self.energy)}"

            menu.add_command(label=status_info, state="disabled")
            menu.add_command(label=hunger_info, state="disabled")
            menu.add_command(label=happiness_info, state="disabled")
            menu.add_command(label=energy_info, state="disabled")

            menu.add_separator()

            # 修改名字选项
            menu.add_command(label="修改名字", command=self.change_pet_name)

            # 喂食子菜单
            feed_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            feed_menu.add_command(label="普通食物", command=lambda: self.feed("普通食物"))
            feed_menu.add_command(label="美味大餐", command=lambda: self.feed("美味大餐"))
            feed_menu.add_command(label="健康食品", command=lambda: self.feed("健康食品"))
            menu.add_cascade(label="喂食", menu=feed_menu)

            # 待办事项子菜单
            todo_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            todo_menu.add_command(label="添加待办事项", command=self.add_todo)
            todo_menu.add_command(label="查看待办事项", command=self.view_todo)
            todo_menu.add_command(label="显示/隐藏待办事项", command=self.toggle_todo)
            todo_menu.add_command(label="开启/关闭提醒", command=self.toggle_todo_reminder)
            menu.add_cascade(label="待办事项", menu=todo_menu)

            # 系统状态子菜单
            system_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            system_menu.add_command(label="显示/隐藏系统状态", command=self.toggle_system_stats)
            menu.add_cascade(label="系统状态", menu=system_menu)

            # 运动提醒子菜单
            exercise_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            exercise_menu.add_command(label="开启运动提醒", command=self.enable_exercise_reminder)
            exercise_menu.add_command(label="关闭运动提醒", command=self.disable_exercise_reminder)
            exercise_menu.add_separator()
            exercise_menu.add_command(label="设置提醒间隔", command=self.set_exercise_interval)
            menu.add_cascade(label="运动提醒", menu=exercise_menu)

            # 学习模式子菜单
            study_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            study_menu.add_command(label="开始学习", command=self.start_study_session)
            study_menu.add_command(label="结束学习", command=self.end_study_session)
            study_menu.add_separator()
            study_menu.add_command(label="查看学习统计", command=self.show_study_stats)
            study_menu.add_command(label="设置学习提醒间隔", command=self.set_study_break_interval)
            study_menu.add_command(label="开启/关闭学习模式", command=self.toggle_study_mode)
            menu.add_cascade(label="学习模式", menu=study_menu)

            # 游戏子菜单
            game_menu = tk.Menu(menu, tearoff=0, font=('Microsoft YaHei', 9))
            game_menu.add_command(label="猜数字游戏", command=self.play_guess_number)
            game_menu.add_command(label="记忆游戏", command=self.play_memory_game)
            menu.add_cascade(label="迷你游戏", menu=game_menu)

            menu.add_separator()
            menu.add_command(label="退出", command=self.quit)

            # 显示菜单
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()
        except Exception as e:
            print(f"右键菜单出错: {e}")

    def enable_exercise_reminder(self):
        # 开启运动提醒
        self.exercise_reminder_enabled = True
        self.last_exercise_time = time.time()
        self.show_tip(f"运动提醒已开启，每{self.exercise_interval}分钟提醒一次")

    def disable_exercise_reminder(self):
        # 关闭运动提醒
        self.exercise_reminder_enabled = False
        self.show_tip("运动提醒已关闭")

    def set_exercise_interval(self):
        # 设置运动提醒间隔
        interval_window = tk.Toplevel(self.root)
        interval_window.title("设置运动提醒间隔")
        interval_window.geometry("300x150")
        interval_window.attributes('-topmost', True)

        tk.Label(interval_window, text="请输入提醒间隔(分钟):", font=('Microsoft YaHei', 10)).pack(pady=10)

        interval_entry = tk.Entry(interval_window, width=10, font=('Microsoft YaHei', 10))
        interval_entry.pack(pady=10)
        interval_entry.insert(0, str(self.exercise_interval))

        def save_interval():
            try:
                new_interval = int(interval_entry.get())
                if 1 <= new_interval <= 180:  # 限制在1-180分钟之间
                    self.exercise_interval = new_interval
                    interval_window.destroy()
                    self.show_tip(f"运动提醒间隔已设置为{new_interval}分钟")
                else:
                    self.show_tip("请输入1-180之间的数字")
            except ValueError:
                self.show_tip("请输入有效数字")

        button_frame = tk.Frame(interval_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="确定", command=save_interval, font=('Microsoft YaHei', 9)).pack(side=tk.LEFT,
                                                                                                      padx=5)
        tk.Button(button_frame, text="取消", command=interval_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def toggle_study_mode(self):
        # 切换学习模式
        self.study_mode_enabled = not self.study_mode_enabled
        if self.study_mode_enabled:
            self.show_tip("学习模式已开启！")
        else:
            # 如果关闭学习模式，结束当前学习会话
            if self.study_session_active:
                self.end_study_session()
            self.show_tip("学习模式已关闭")

    def start_study_session(self):
        # 开始学习会话
        if not self.study_mode_enabled:
            self.show_tip("请先开启学习模式！")
            return

        if self.study_session_active:
            self.show_tip("学习会话已经在进行中！")
            return

        self.study_session_active = True
        self.study_start_time = time.time()
        self.last_study_break_time = self.study_start_time
        self.state = "studying"
        self.change_gif("studying")
        self.show_tip("学习会话开始！加油！", 5000)

    def end_study_session(self):
        # 结束学习会话
        if not self.study_session_active:
            self.show_tip("没有活跃的学习会话！")
            return

        # 计算本次学习时间并累加到总时间
        current_session_time = time.time() - self.study_start_time
        self.total_study_time += current_session_time

        # 格式化时间显示
        session_minutes = int(current_session_time / 60)
        total_minutes = int(self.total_study_time / 60)

        self.study_session_active = False

        # 恢复宠物状态
        if self.happiness > 80:
            self.state = "happy"
        else:
            self.state = "normal"
        self.change_gif(self.state)

        self.show_tip(f"学习会话结束！\n本次学习: {session_minutes}分钟\n总学习时间: {total_minutes}分钟", 8000)

    def show_study_stats(self):
        # 显示学习统计
        total_minutes = int(self.total_study_time / 60)
        hours = total_minutes // 60
        minutes = total_minutes % 60

        if hours > 0:
            time_str = f"{hours}小时{minutes}分钟"
        else:
            time_str = f"{minutes}分钟"

        if self.study_session_active:
            current_session_time = time.time() - self.study_start_time
            current_minutes = int(current_session_time / 60)
            stats_text = f"总学习时间: {time_str}\n当前会话: {current_minutes}分钟"
        else:
            stats_text = f"总学习时间: {time_str}"

        self.show_tip(stats_text, 10000)

    def set_study_break_interval(self):
        # 设置学习休息提醒间隔
        interval_window = tk.Toplevel(self.root)
        interval_window.title("设置学习休息提醒间隔")
        interval_window.geometry("300x150")
        interval_window.attributes('-topmost', True)

        tk.Label(interval_window, text="请输入提醒间隔(分钟):", font=('Microsoft YaHei', 10)).pack(pady=10)

        interval_entry = tk.Entry(interval_window, width=10, font=('Microsoft YaHei', 10))
        interval_entry.pack(pady=10)
        interval_entry.insert(0, str(self.study_break_interval))

        def save_interval():
            try:
                new_interval = int(interval_entry.get())
                if 10 <= new_interval <= 120:  # 限制在10-120分钟之间
                    self.study_break_interval = new_interval
                    interval_window.destroy()
                    self.show_tip(f"学习休息提醒间隔已设置为{new_interval}分钟")
                else:
                    self.show_tip("请输入10-120之间的数字")
            except ValueError:
                self.show_tip("请输入有效数字")

        button_frame = tk.Frame(interval_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="确定", command=save_interval, font=('Microsoft YaHei', 9)).pack(side=tk.LEFT,
                                                                                                      padx=5)
        tk.Button(button_frame, text="取消", command=interval_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def change_pet_name(self):
        # 修改宠物名字
        name_window = tk.Toplevel(self.root)
        name_window.title("修改宠物名字")
        name_window.geometry("300x120")
        name_window.attributes('-topmost', True)

        # 优化字体
        tk.Label(name_window, text="请输入新的宠物名字:", font=('Microsoft YaHei', 10)).pack(pady=10)

        name_entry = tk.Entry(name_window, width=20, font=('Microsoft YaHei', 10))
        name_entry.pack(pady=5)
        name_entry.insert(0, self.pet_name)  # 当前名字

        def save_name():
            new_name = name_entry.get().strip()
            if new_name:
                self.pet_name = new_name
                name_window.destroy()
                self.show_tip(f"本王的名字是{self.pet_name}！")
            else:
                self.show_tip("名字不能为空！")

        button_frame = tk.Frame(name_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="确定", command=save_name, font=('Microsoft YaHei', 9)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="取消", command=name_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def add_todo(self):
        # 弹出窗口让用户添加待办事项
        todo_window = tk.Toplevel(self.root)
        todo_window.title("添加待办事项")
        todo_window.geometry("300x150")
        todo_window.attributes('-topmost', True)

        tk.Label(todo_window, text="请输入待办事项:", font=('Microsoft YaHei', 10)).pack(pady=10)

        todo_entry = tk.Entry(todo_window, width=30, font=('Microsoft YaHei', 10))
        todo_entry.pack(pady=10)

        def save_todo():
            todo_text = todo_entry.get().strip()
            if todo_text:
                self.todo_items.append(todo_text)
                todo_window.destroy()
                self.show_tip("待办事项已添加！")
                # 如果有待办事项提醒，触发提醒动画
                if self.has_todo_reminder:
                    self.state = "reminder"
                    self.change_gif("reminder")
                    # 30秒后自动关闭提醒
                    self.root.after(30000, self.auto_close_todo_reminder)
            else:
                self.show_tip("待办事项不能为空！")

        button_frame = tk.Frame(todo_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="添加", command=save_todo, font=('Microsoft YaHei', 9)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="取消", command=todo_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def view_todo(self):
        # 查看和删除待办事项
        if not self.todo_items:
            self.show_tip("没有待办事项")
            return

        todo_window = tk.Toplevel(self.root)
        todo_window.title("待办事项列表")
        todo_window.geometry("300x200")
        todo_window.attributes('-topmost', True)

        tk.Label(todo_window, text="待办事项列表:", font=('Microsoft YaHei', 10)).pack(pady=10)

        # 创建列表框显示待办事项
        listbox = tk.Listbox(todo_window, width=35, height=8, font=('Microsoft YaHei', 9))
        listbox.pack(pady=10)

        for i, item in enumerate(self.todo_items):
            listbox.insert(tk.END, f"{i + 1}. {item}")

        def delete_selected():
            selected = listbox.curselection()
            if selected:
                index = selected[0]
                self.todo_items.pop(index)
                todo_window.destroy()
                self.show_tip("待办事项已删除！")
                self.view_todo()  # 刷新列表

        button_frame = tk.Frame(todo_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="删除选中", command=delete_selected, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="关闭", command=todo_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def toggle_todo(self):
        # 切换待办事项显示状态
        self.todo_visible = not self.todo_visible
        if self.todo_visible and self.todo_items:
            self.show_tip("待办事项已显示")
        elif not self.todo_visible:
            self.show_tip("待办事项已隐藏")
        else:
            self.show_tip("请先添加待办事项")

    def toggle_todo_reminder(self):
        # 切换待办事项提醒
        self.has_todo_reminder = not self.has_todo_reminder
        if self.has_todo_reminder:
            self.show_tip("待办事项提醒已开启")
            if self.todo_items:
                self.state = "reminder"
                self.change_gif("reminder")
                # 30秒后自动关闭提醒
                self.root.after(30000, self.auto_close_todo_reminder)
        else:
            self.show_tip("待办事项提醒已关闭")
            # 恢复默认状态
            if self.happiness > 80:
                self.state = "happy"
            else:
                self.state = "normal"
            self.change_gif(self.state)

    def auto_close_todo_reminder(self):
        # 30秒后自动关闭待办事项提醒
        if self.has_todo_reminder and self.state == "reminder":
            self.has_todo_reminder = False
            self.show_tip("待办事项提醒已自动关闭")
            # 恢复默认状态
            if self.happiness > 80:
                self.state = "happy"
            else:
                self.state = "normal"
            self.change_gif(self.state)

    def toggle_system_stats(self):
        # 切换系统状态显示
        self.system_stats_visible = not self.system_stats_visible
        if self.system_stats_visible:
            self.show_tip("系统状态已显示")
        else:
            self.show_tip("系统状态已隐藏")

    def play_guess_number(self):
        # 猜数字游戏
        self.happiness = min(100, self.happiness + 10)

        game_window = tk.Toplevel(self.root)
        game_window.title("猜数字游戏")
        game_window.geometry("300x200")
        game_window.attributes('-topmost', True)

        target_number = random.randint(1, 10)
        attempts = 0
        max_attempts = 3

        tk.Label(game_window, text="猜一个1-10之间的数字:", font=('Microsoft YaHei', 10)).pack(pady=10)

        guess_entry = tk.Entry(game_window, width=10, font=('Microsoft YaHei', 10))
        guess_entry.pack(pady=10)

        result_label = tk.Label(game_window, text="", fg="blue", font=('Microsoft YaHei', 9))
        result_label.pack(pady=10)

        def check_guess():
            nonlocal attempts
            try:
                guess = int(guess_entry.get())
                attempts += 1

                if guess == target_number:
                    result_label.config(text=f"恭喜！猜对了！\n用了{attempts}次尝试", fg="green")
                    self.happiness = min(100, self.happiness + 20)
                    self.show_tip("游戏胜利！心情大好！")
                    guess_button.config(state="disabled")
                elif attempts >= max_attempts:
                    result_label.config(text=f"游戏结束！答案是{target_number}", fg="red")
                    guess_button.config(state="disabled")
                elif guess < target_number:
                    result_label.config(text="猜小了！再试一次", fg="orange")
                else:
                    result_label.config(text="猜大了！再试一次", fg="orange")

            except ValueError:
                result_label.config(text="请输入有效数字！", fg="red")

        button_frame = tk.Frame(game_window)
        button_frame.pack(pady=10)

        guess_button = tk.Button(button_frame, text="猜", command=check_guess, font=('Microsoft YaHei', 9))
        guess_button.pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="关闭", command=game_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def play_memory_game(self):
        # 记忆游戏
        self.happiness = min(100, self.happiness + 10)

        game_window = tk.Toplevel(self.root)
        game_window.title("记忆游戏")
        game_window.geometry("300x250")
        game_window.attributes('-topmost', True)

        # 生成随机序列
        sequence = [random.choice(["红色", "蓝色", "绿色", "黄色"]) for _ in range(4)]

        tk.Label(game_window, text="记住这个颜色序列:", font=('Microsoft YaHei', 10)).pack(pady=10)

        sequence_label = tk.Label(game_window, text=" → ".join(sequence), font=('Microsoft YaHei', 12, 'bold'))
        sequence_label.pack(pady=10)

        # 3秒后隐藏序列
        game_window.after(3000, lambda: sequence_label.config(text="??? → ??? → ??? → ???"))

        tk.Label(game_window, text="请输入你记住的序列(用空格分隔):", font=('Microsoft YaHei', 10)).pack(pady=10)

        guess_entry = tk.Entry(game_window, width=30, font=('Microsoft YaHei', 10))
        guess_entry.pack(pady=10)

        result_label = tk.Label(game_window, text="", fg="blue", font=('Microsoft YaHei', 9))
        result_label.pack(pady=10)

        def check_sequence():
            try:
                user_guess = guess_entry.get().strip().split()
                if user_guess == sequence:
                    result_label.config(text="恭喜！记忆正确！", fg="green")
                    self.happiness = min(100, self.happiness + 25)
                    self.show_tip("记忆力真棒！心情大好！")
                else:
                    result_label.config(text=f"错误！正确答案是: {' → '.join(sequence)}", fg="red")

            except Exception as e:
                result_label.config(text="输入格式错误！", fg="red")

        button_frame = tk.Frame(game_window)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="提交", command=check_sequence, font=('Microsoft YaHei', 9)).pack(side=tk.LEFT,
                                                                                                       padx=5)
        tk.Button(button_frame, text="关闭", command=game_window.destroy, font=('Microsoft YaHei', 9)).pack(
            side=tk.LEFT, padx=5)

    def feed(self, food_type):
        # 喂食宠物
        try:
            if food_type == "普通食物":
                self.hunger = min(100, self.hunger + 30)
                self.happiness = min(100, self.happiness + 10)
                self.show_tip("谢谢你的一般普通食物！")
            elif food_type == "美味大餐":
                self.hunger = min(100, self.hunger + 50)
                self.happiness = min(100, self.happiness + 20)
                self.show_tip("就应该给本王吃美味大餐！")
            elif food_type == "健康食品":
                self.hunger = min(100, self.hunger + 20)
                self.energy = min(100, self.energy + 30)
                self.show_tip("这健康食品吃着让本王好无力！")

            # 短暂显示快乐状态
            self.change_gif("happy")
            if self.running:
                self.root.after(3000, lambda: self.change_gif(self.state))
        except Exception as e:
            print(f"喂食时出错: {e}")

    def quit(self):
        # 退出程序
        print("正在退出程序...")
        self.running = False
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
        sys.exit(0)

    def run(self):
        # 运行主循环
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"主循环出错: {e}")
        finally:
            self.quit()


# 创建并运行宠物
if __name__ == "__main__":
    try:
        pet = DesktopPet()
        pet.run()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")