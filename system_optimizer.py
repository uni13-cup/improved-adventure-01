import time
import psutil
import os
import sqlite3
import threading
import tkinter as tk
from tkinter import messagebox
import json

class SystemOptimizer:
    def __init__(self):
        self.performance_logs = []
        self.db_path = os.path.join(os.getcwd(), "taiji_health.db")
    
    def start_performance_monitor(self, duration=30):
        """启动性能监控"""
        print("开始系统性能监控...")
        start_time = time.time()
        
        while time.time() - start_time < duration:
            # 收集CPU使用率
            cpu_percent = psutil.cpu_percent(interval=0.5)
            
            # 收集内存使用情况
            memory = psutil.virtual_memory()
            memory_used = memory.used / (1024 * 1024)  # 转换为MB
            memory_percent = memory.percent
            
            # 收集磁盘I/O
            disk_io = psutil.disk_io_counters()
            
            # 记录日志
            log_entry = {
                "timestamp": time.time(),
                "cpu_percent": cpu_percent,
                "memory_used_mb": memory_used,
                "memory_percent": memory_percent,
                "disk_reads": disk_io.read_count,
                "disk_writes": disk_io.write_count
            }
            self.performance_logs.append(log_entry)
            
            time.sleep(0.5)
        
        print("性能监控完成")
        self._save_performance_logs()
        return self._generate_performance_report()
    
    def _save_performance_logs(self):
        """保存性能日志"""
        try:
            with open("performance_logs.json", "w", encoding="utf-8") as f:
                json.dump(self.performance_logs, f, ensure_ascii=False, indent=2)
            print(f"性能日志已保存到 performance_logs.json")
        except Exception as e:
            print(f"保存性能日志时出错: {e}")
    
    def _generate_performance_report(self):
        """生成性能报告"""
        if not self.performance_logs:
            return "无性能数据"
        
        cpu_avg = sum(log["cpu_percent"] for log in self.performance_logs) / len(self.performance_logs)
        memory_avg = sum(log["memory_used_mb"] for log in self.performance_logs) / len(self.performance_logs)
        memory_percent_avg = sum(log["memory_percent"] for log in self.performance_logs) / len(self.performance_logs)
        
        report = f"""=== 系统性能报告 ===
平均CPU使用率: {cpu_avg:.2f}%
平均内存使用: {memory_avg:.2f} MB ({memory_percent_avg:.2f}%)
最大CPU使用率: {max(log["cpu_percent"] for log in self.performance_logs):.2f}%
最大内存使用: {max(log["memory_used_mb"] for log in self.performance_logs):.2f} MB
日志总数: {len(self.performance_logs)}
"""
        
        # 性能问题检测
        if cpu_avg > 70:
            report += "警告: CPU使用率过高，可能存在性能瓶颈\n"
        if memory_percent_avg > 80:
            report += "警告: 内存使用率过高，建议检查内存泄漏\n"
        
        print(report)
        return report
    
    def optimize_database(self):
        """优化数据库性能"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 执行VACUUM命令优化数据库
            print("开始优化数据库...")
            start_time = time.time()
            cursor.execute("VACUUM")
            
            # 创建索引以加速查询
            tables = ["users", "health_records", "favorite_actions"]
            for table in tables:
                try:
                    # 检查表是否存在
                    cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}';")
                    if cursor.fetchone():
                        # 为常用查询字段创建索引
                        if table == "users":
                            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);")
                        elif table == "health_records":
                            cursor.execute("CREATE INDEX IF NOT EXISTS idx_health_records_user_id ON health_records(user_id);")
                            cursor.execute("CREATE INDEX IF NOT EXISTS idx_health_records_date ON health_records(record_date);")
                        elif table == "favorite_actions":
                            cursor.execute("CREATE INDEX IF NOT EXISTS idx_favorite_actions_user_id ON favorite_actions(user_id);")
                except Exception as e:
                    print(f"优化表 {table} 时出错: {e}")
            
            conn.commit()
            conn.close()
            
            end_time = time.time()
            print(f"数据库优化完成，耗时: {end_time - start_time:.2f} 秒")
            return True
        except Exception as e:
            print(f"数据库优化失败: {e}")
            return False
    
    def clean_cache_files(self):
        """清理缓存文件"""
        try:
            # 清理临时文件
            temp_dir = os.path.join(os.getcwd(), "temp")
            if os.path.exists(temp_dir):
                file_count = 0
                for file in os.listdir(temp_dir):
                    file_path = os.path.join(temp_dir, file)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        file_count += 1
                print(f"清理了 {file_count} 个临时文件")
            
            # 清理旧日志文件（保留最近7天的）
            log_files = [f for f in os.listdir(os.getcwd()) if f.endswith(".log")]
            for log_file in log_files:
                file_path = os.path.join(os.getcwd(), log_file)
                file_time = os.path.getmtime(file_path)
                if time.time() - file_time > 7 * 24 * 60 * 60:  # 7天
                    os.remove(file_path)
                    print(f"删除旧日志文件: {log_file}")
            
            return True
        except Exception as e:
            print(f"清理缓存失败: {e}")
            return False
    
    def run_all_optimizations(self):
        """运行所有优化操作"""
        print("=== 开始系统优化 ===")
        
        # 优化数据库
        db_result = self.optimize_database()
        
        # 清理缓存
        cache_result = self.clean_cache_files()
        
        # 监控性能
        report = self.start_performance_monitor(duration=10)  # 简短监控
        
        print("=== 系统优化完成 ===")
        return {
            "database_optimized": db_result,
            "cache_cleaned": cache_result,
            "performance_report": report
        }

# 为主要界面添加性能优化按钮
def add_optimization_button_to_ui(parent_window, user_id=None):
    """向主界面添加优化按钮"""
    def run_optimization():
        optimizer = SystemOptimizer()
        
        # 创建进度窗口 - 使用与登录界面一致的风格
        progress_window = tk.Toplevel(parent_window)
        progress_window.title("系统优化")
        progress_window.geometry("400x200")
        progress_window.minsize(350, 180)  # 设置最小尺寸
        progress_window.configure(bg="#f0f0f0")
        progress_window.resizable(True, True)  # 允许调整大小以支持多分辨率适配
        
        # 居中窗口
        def center_window(window):
            window.update_idletasks()
            width = window.winfo_width()
            height = window.winfo_height()
            x = (window.winfo_screenwidth() // 2) - (width // 2)
            y = (window.winfo_screenheight() // 2) - (height // 2)
            window.geometry(f"{width}x{height}+{x}+{y}")
        
        center_window(progress_window)
        
        # 设置中文显示和字体
        progress_window.option_add("*Font", "SimHei 10")
        
        # 创建标题标签 - 使用与登录界面一致的字体样式
        title_label = tk.Label(progress_window, text="太极健康系统 - 系统优化", 
                              font=("SimHei", 14, "bold"), bg="#f0f0f0")
        title_label.pack(pady=10)
        
        # 状态标签
        status_label = tk.Label(progress_window, text="正在执行系统优化，请稍候...", bg="#f0f0f0")
        status_label.pack(pady=10)
        
        # 进度条 - 使用ttk主题并应用样式
        progress_var = tk.DoubleVar()
        progress_bar = tk.ttk.Progressbar(progress_window, variable=progress_var, maximum=100, length=200)
        progress_bar.pack(pady=10, padx=20)
        
        # 窗口大小变化时更新界面布局
        def on_resize(event):
            if event.widget == progress_window:
                # 动态调整字体大小
                window_width = progress_window.winfo_width()
                title_size = min(14, max(12, window_width // 30))
                
                if hasattr(title_label, 'config'):
                    title_label.config(font=("SimHei", title_size, "bold"))
                
                # 调整进度条长度
                progress_bar.config(length=min(400, max(200, window_width - 40)))
        
        progress_window.bind("<Configure>", on_resize)
        
        # 在线程中运行优化
        def optimize_thread():
            try:
                # 逐步更新进度
                progress_var.set(20)
                progress_window.update_idletasks()
                
                # 优化数据库
                optimizer.optimize_database()
                progress_var.set(50)
                progress_window.update_idletasks()
                
                # 清理缓存
                optimizer.clean_cache_files()
                progress_var.set(80)
                progress_window.update_idletasks()
                
                # 简短性能监控
                report = optimizer.start_performance_monitor(duration=5)
                progress_var.set(100)
                
                # 显示优化结果
                parent_window.after(100, lambda: show_results(report))
            except Exception as e:
                parent_window.after(100, lambda: messagebox.showerror("优化失败", f"系统优化过程中出现错误:\n{str(e)}"))
            finally:
                parent_window.after(100, progress_window.destroy)
        
        def show_results(report):
            # 创建结果窗口 - 使用与登录界面一致的风格
            result_window = tk.Toplevel(parent_window)
            result_window.title("优化结果")
            result_window.geometry("500x400")
            result_window.minsize(400, 300)  # 设置最小尺寸
            result_window.configure(bg="#f0f0f0")
            result_window.resizable(True, True)  # 允许调整大小以支持多分辨率适配
            
            center_window(result_window)
            
            # 创建标题标签
            title_label_result = tk.Label(result_window, text="太极健康系统 - 优化结果", 
                                         font=("SimHei", 14, "bold"), bg="#f0f0f0")
            title_label_result.pack(pady=10)
            
            # 创建内容框架 - 使用弹性布局
            content_frame = tk.Frame(result_window, bg="#f0f0f0")
            content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
            
            # 文本框 - 设置与登录界面一致的字体和背景
            text_widget = tk.Text(content_frame, wrap=tk.WORD, font=("SimHei", 10), 
                                 bg="white", relief=tk.SUNKEN, bd=1)
            text_widget.pack(fill=tk.BOTH, expand=True)
            
            # 添加滚动条
            scrollbar = tk.Scrollbar(text_widget, orient=tk.VERTICAL, command=text_widget.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            text_widget.config(yscrollcommand=scrollbar.set)
            
            # 插入内容
            text_widget.insert(tk.END, "系统优化已完成！\n\n")
            text_widget.insert(tk.END, report)
            text_widget.insert(tk.END, "\n\n建议：")
            text_widget.insert(tk.END, "\n1. 定期运行系统优化以保持最佳性能")
            text_widget.insert(tk.END, "\n2. 在动作检测时关闭其他占用资源的应用")
            text_widget.insert(tk.END, "\n3. 保持数据库定期备份")
            
            text_widget.config(state=tk.DISABLED)
            
            # 按钮框架 - 使用与登录界面一致的布局方式
            button_frame = tk.Frame(result_window, bg="#f0f0f0")
            button_frame.pack(pady=15, fill=tk.X, padx=20)
            button_frame.columnconfigure(0, weight=1)
            button_frame.columnconfigure(1, weight=0)
            button_frame.columnconfigure(2, weight=1)
            
            # 确定按钮 - 使用与登录界面一致的颜色方案和悬停效果
            def on_ok_button_enter(e):
                ok_button.config(bg="#66BB6A")
            
            def on_ok_button_leave(e):
                ok_button.config(bg="#4CAF50")
            
            ok_button = tk.Button(button_frame, text="确定", width=12, bg="#4CAF50", fg="white", 
                                 font=("SimHei", 10, "bold"), relief=tk.RAISED, bd=1,
                                 command=result_window.destroy)
            ok_button.grid(row=0, column=1, pady=5)
            
            # 添加悬停效果以增强交互反馈
            ok_button.bind("<Enter>", on_ok_button_enter)
            ok_button.bind("<Leave>", on_ok_button_leave)
            
            # 窗口大小变化时更新界面布局
            def on_resize_result(event):
                if event.widget == result_window:
                    # 动态调整字体大小
                    window_width = result_window.winfo_width()
                    title_size = min(14, max(12, window_width // 35))
                    
                    if hasattr(title_label_result, 'config'):
                        title_label_result.config(font=("SimHei", title_size, "bold"))
            
            result_window.bind("<Configure>", on_resize_result)
        
        # 启动优化线程
        thread = threading.Thread(target=optimize_thread)
        thread.daemon = True
        thread.start()
    
    # 优化按钮 - 使用与登录界面按钮一致的样式和悬停效果
    def on_enter(e):
        optimize_button.config(bg="#FFA726")
    
    def on_leave(e):
        optimize_button.config(bg="#FF9800")
    
    optimize_button = tk.Button(parent_window, text="系统优化", bg="#FF9800", fg="white", 
                             font=("SimHei", 10, "bold"), relief=tk.RAISED, bd=1, 
                             padx=10, pady=5, command=run_optimization)
    
    # 添加悬停效果以增强交互反馈
    optimize_button.bind("<Enter>", on_enter)
    optimize_button.bind("<Leave>", on_leave)
    return optimize_button

def test_resolution_adaptation():
    """测试多分辨率适配功能"""
    print("\n=== 多分辨率适配测试 ===")
    print("验证界面元素在不同分辨率下的适配逻辑:")
    
    # 模拟不同窗口宽度
    test_widths = [800, 1024, 1280, 1920]
    
    print("\n窗口宽度 -> 标题字体大小 -> 进度条长度")
    print("----------------------------------------")
    
    for width in test_widths:
        # 模拟进度窗口的自适应逻辑
        title_size = min(14, max(12, width // 30))
        progress_bar_length = min(400, max(200, width - 40))
        
        print(f"{width}px -> {title_size}px -> {progress_bar_length}px")
    
    print("\n结果窗口自适应测试:")
    print("窗口宽度 -> 标题字体大小")
    print("------------------------")
    
    for width in test_widths:
        # 模拟结果窗口的自适应逻辑
        title_size = min(14, max(12, width // 35))
        print(f"{width}px -> {title_size}px")
    
    print("\n多分辨率适配测试完成，界面元素将根据窗口大小自动调整")

# 主函数，用于直接运行优化
def main():
    print("太极健康系统 - 性能优化工具")
    print("1. 运行系统优化")
    print("2. 查看性能报告")
    print("3. 测试多分辨率适配")
    print("4. 退出")
    
    choice = input("请选择操作: ")
    
    optimizer = SystemOptimizer()
    
    if choice == "1":
        results = optimizer.run_all_optimizations()
        print("\n优化结果:")
        print(f"数据库优化: {'成功' if results['database_optimized'] else '失败'}")
        print(f"缓存清理: {'成功' if results['cache_cleaned'] else '失败'}")
    elif choice == "2":
        try:
            with open("performance_logs.json", "r", encoding="utf-8") as f:
                logs = json.load(f)
                print(f"\n加载了 {len(logs)} 条性能日志记录")
                
                if logs:
                    # 计算平均值
                    cpu_avg = sum(log["cpu_percent"] for log in logs) / len(logs)
                    memory_avg = sum(log["memory_used_mb"] for log in logs) / len(logs)
                    
                    print(f"平均CPU使用率: {cpu_avg:.2f}%")
                    print(f"平均内存使用: {memory_avg:.2f} MB")
        except FileNotFoundError:
            print("未找到性能日志文件，请先运行系统优化")
    elif choice == "3":
        test_resolution_adaptation()
    elif choice == "4":
        print("感谢使用，再见！")
    else:
        print("无效的选择")

if __name__ == "__main__":
    main()