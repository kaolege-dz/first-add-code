import json
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List, Dict, Any


class Question:
    """题目类"""

    def __init__(self, qid: int, qtype: str, content: str,
                 options: List[str], answer: str, explanation: str):
        self.id = qid
        self.type = qtype
        self.content = content
        self.options = options
        self.answer = answer
        self.explanation = explanation


class JavaExamSystemGUI:
    """Java题库学习系统 - 图形界面版"""

    def __init__(self, root):
        self.root = root
        self.root.title("Java题库学习系统 - 图形界面版")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')

        # 初始化数据
        self.all_questions = []
        self.answer_history = {}
        self.correct_count = 0
        self.total_attempted = 0
        self.current_question_index = 0
        self.current_questions = []

        # 加载题目
        self.load_questions_from_json("questions.json")

        # 创建界面
        self.create_widgets()

        # 显示第一题
        self.show_question(0)

    def load_questions_from_json(self, json_file_path: str):
        """从JSON文件加载题目"""
        try:
            if not os.path.exists(json_file_path):
                messagebox.showerror("错误", f"找不到JSON文件: {json_file_path}")
                return

            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)

            if "questions" not in data:
                messagebox.showerror("错误", "JSON文件格式不正确，缺少'questions'字段")
                return

            for q_data in data["questions"]:
                question = Question(
                    qid=q_data["id"],
                    qtype=q_data["type"],
                    content=q_data["content"],
                    options=q_data["options"],
                    answer=q_data["answer"],
                    explanation=q_data["explanation"]
                )
                self.all_questions.append(question)

            # 默认显示所有题目
            self.current_questions = self.all_questions.copy()

        except Exception as e:
            messagebox.showerror("错误", f"加载题目时出错: {e}")

    def create_widgets(self):
        """创建界面组件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重，使组件可以随窗口调整大小
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 标题
        title_label = ttk.Label(main_frame, text="Java题库学习系统",
                                font=("Arial", 16, "bold"), foreground="#2c3e50")
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        # 创建左侧菜单框架
        menu_frame = ttk.LabelFrame(main_frame, text="功能菜单", padding="10")
        menu_frame.grid(row=1, column=0, sticky=(tk.N, tk.S), padx=(0, 10))

        # 菜单按钮
        menu_buttons = [
            ("随机练习", self.start_random_practice),
            ("按题型练习", self.show_question_type_menu),
            ("按题号练习", self.practice_by_id),
            ("模拟考试", self.start_mock_exam),
            ("成绩统计", self.show_statistics),
            ("错题回顾", self.review_wrong_answers),
            ("退出系统", self.root.quit)
        ]

        for i, (text, command) in enumerate(menu_buttons):
            btn = ttk.Button(menu_frame, text=text, command=command, width=15)
            btn.grid(row=i, column=0, pady=5, sticky=(tk.W, tk.E))

        # 创建题目显示区域
        question_frame = ttk.LabelFrame(main_frame, text="题目区域", padding="10")
        question_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        question_frame.columnconfigure(0, weight=1)

        # 题目信息栏
        info_frame = ttk.Frame(question_frame)
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        self.question_info = ttk.Label(info_frame, text="第1题/共215题 - 单选题",
                                       font=("Arial", 10, "bold"), foreground="#34495e")
        self.question_info.grid(row=0, column=0, sticky=tk.W)

        self.score_info = ttk.Label(info_frame, text="正确率: 0.0%",
                                    font=("Arial", 10), foreground="#27ae60")
        self.score_info.grid(row=0, column=1, sticky=tk.E)
        info_frame.columnconfigure(1, weight=1)

        # 题目内容区域
        content_frame = ttk.Frame(question_frame)
        content_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        content_frame.columnconfigure(0, weight=1)

        self.question_content = scrolledtext.ScrolledText(
            content_frame, wrap=tk.WORD, width=60, height=8, font=("Arial", 11)
        )
        self.question_content.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.question_content.config(state=tk.DISABLED)
        content_frame.rowconfigure(0, weight=1)
        content_frame.columnconfigure(0, weight=1)

        # 选项区域（动态创建）
        self.option_frame = ttk.Frame(question_frame)
        self.option_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        self.option_frame.columnconfigure(0, weight=1)

        # 答案输入区域
        answer_frame = ttk.Frame(question_frame)
        answer_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(answer_frame, text="您的答案:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))

        self.answer_var = tk.StringVar()
        self.answer_entry = ttk.Entry(answer_frame, textvariable=self.answer_var, width=30)
        self.answer_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        answer_frame.columnconfigure(1, weight=1)

        # 按钮区域
        button_frame = ttk.Frame(question_frame)
        button_frame.grid(row=4, column=0, sticky=(tk.W, tk.E))

        self.prev_btn = ttk.Button(button_frame, text="上一题", command=self.previous_question)
        self.prev_btn.grid(row=0, column=0, padx=(0, 10))

        self.submit_btn = ttk.Button(button_frame, text="提交答案", command=self.submit_answer)
        self.submit_btn.grid(row=0, column=1, padx=(0, 10))

        self.next_btn = ttk.Button(button_frame, text="下一题", command=self.next_question)
        self.next_btn.grid(row=0, column=2, padx=(0, 10))

        self.show_answer_btn = ttk.Button(button_frame, text="查看答案", command=self.show_answer)
        self.show_answer_btn.grid(row=0, column=3, padx=(0, 10))

        button_frame.columnconfigure(4, weight=1)

        # 解析区域
        explanation_frame = ttk.LabelFrame(question_frame, text="题目解析", padding="5")
        explanation_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        explanation_frame.columnconfigure(0, weight=1)
        explanation_frame.rowconfigure(0, weight=1)

        self.explanation_text = scrolledtext.ScrolledText(
            explanation_frame, wrap=tk.WORD, width=60, height=6, font=("Arial", 10)
        )
        self.explanation_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.explanation_text.config(state=tk.DISABLED)

        # 创建右侧信息框架
        info_right_frame = ttk.LabelFrame(main_frame, text="练习信息", padding="10")
        info_right_frame.grid(row=1, column=2, sticky=(tk.N, tk.S))

        # 统计信息
        stats_frame = ttk.Frame(info_right_frame)
        stats_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(stats_frame, text="总题数:").grid(row=0, column=0, sticky=tk.W)
        self.total_label = ttk.Label(stats_frame, text="215", font=("Arial", 10, "bold"))
        self.total_label.grid(row=0, column=1, sticky=tk.W, padx=(5, 0))

        ttk.Label(stats_frame, text="已答题:").grid(row=1, column=0, sticky=tk.W)
        self.attempted_label = ttk.Label(stats_frame, text="0", font=("Arial", 10, "bold"))
        self.attempted_label.grid(row=1, column=1, sticky=tk.W, padx=(5, 0))

        ttk.Label(stats_frame, text="正确题:").grid(row=2, column=0, sticky=tk.W)
        self.correct_label = ttk.Label(stats_frame, text="0", font=("Arial", 10, "bold"), foreground="green")
        self.correct_label.grid(row=2, column=1, sticky=tk.W, padx=(5, 0))

        ttk.Label(stats_frame, text="错误题:").grid(row=3, column=0, sticky=tk.W)
        self.wrong_label = ttk.Label(stats_frame, text="0", font=("Arial", 10, "bold"), foreground="red")
        self.wrong_label.grid(row=3, column=1, sticky=tk.W, padx=(5, 0))

        # 题型统计
        type_frame = ttk.Frame(info_right_frame)
        type_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))

        ttk.Label(type_frame, text="题型分布:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W,
                                                                                 pady=(10, 5))

        self.type_stats_text = scrolledtext.ScrolledText(
            type_frame, wrap=tk.WORD, width=25, height=10, font=("Arial", 9)
        )
        self.type_stats_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.type_stats_text.config(state=tk.DISABLED)

        # 更新统计信息
        self.update_stats()

    def show_question(self, index: int):
        """显示指定索引的题目"""
        if index < 0 or index >= len(self.current_questions):
            return

        self.current_question_index = index
        question = self.current_questions[index]

        # 更新题目信息
        question_num = index + 1
        total_questions = len(self.current_questions)
        type_name = self.get_type_name(question.type)
        self.question_info.config(
            text=f"第{question_num}题/共{total_questions}题 - {type_name}"
        )

        # 显示题目内容
        self.question_content.config(state=tk.NORMAL)
        self.question_content.delete(1.0, tk.END)
        self.question_content.insert(1.0, question.content)
        self.question_content.config(state=tk.DISABLED)

        # 清空选项区域
        for widget in self.option_frame.winfo_children():
            widget.destroy()

        # 显示选项（如果是选择题）
        if question.options:
            # 创建单选或多选按钮
            if question.type in ["SINGLE_CHOICE", "JUDGMENT"]:
                self.option_var = tk.StringVar()
                for i, option in enumerate(question.options):
                    rb = ttk.Radiobutton(self.option_frame, text=option,
                                         variable=self.option_var, value=chr(65 + i))
                    rb.grid(row=i, column=0, sticky=tk.W, pady=2)
            elif question.type == "MULTI_CHOICE":
                self.option_vars = []
                for i, option in enumerate(question.options):
                    var = tk.BooleanVar()
                    cb = ttk.Checkbutton(self.option_frame, text=option, variable=var)
                    cb.grid(row=i, column=0, sticky=tk.W, pady=2)
                    self.option_vars.append((var, chr(65 + i)))

        # 清空答案输入框
        self.answer_var.set("")

        # 清空解析区域
        self.explanation_text.config(state=tk.NORMAL)
        self.explanation_text.delete(1.0, tk.END)
        self.explanation_text.config(state=tk.DISABLED)

        # 更新按钮状态
        self.prev_btn.config(state=tk.NORMAL if index > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if index < len(self.current_questions) - 1 else tk.DISABLED)

        # 如果已经回答过，显示答案和解析
        if question.id in self.answer_history:
            self.show_answer()

    def submit_answer(self):
        """提交答案并检查"""
        if not self.current_questions:
            return

        question = self.current_questions[self.current_question_index]
        user_answer = ""

        # 获取用户答案
        if question.type in ["SINGLE_CHOICE", "JUDGMENT"]:
            if hasattr(self, 'option_var'):
                user_answer = self.option_var.get()
        elif question.type == "MULTI_CHOICE":
            if hasattr(self, 'option_vars'):
                selected = []
                for var, value in self.option_vars:
                    if var.get():
                        selected.append(value)
                user_answer = "".join(selected)
        else:
            user_answer = self.answer_var.get().strip()

        if not user_answer:
            messagebox.showwarning("提示", "请先输入答案！")
            return

        # 检查答案
        is_correct = user_answer.upper() == question.answer.upper()

        # 更新答题记录
        self.total_attempted += 1
        if is_correct:
            self.correct_count += 1

        self.answer_history[question.id] = is_correct

        # 显示结果
        if is_correct:
            messagebox.showinfo("结果", "✓ 回答正确！")
        else:
            messagebox.showerror("结果", f"✗ 回答错误！\n正确答案: {question.answer}")

        # 显示解析
        self.show_answer()

        # 更新统计信息
        self.update_stats()

        # 自动跳到下一题（如果不是最后一题）
        if self.current_question_index < len(self.current_questions) - 1:
            self.root.after(1000, self.next_question)  # 1秒后自动下一题

    def show_answer(self):
        """显示答案和解析"""
        if not self.current_questions:
            return

        question = self.current_questions[self.current_question_index]

        # 显示解析
        self.explanation_text.config(state=tk.NORMAL)
        self.explanation_text.delete(1.0, tk.END)

        # 显示正确答案
        self.explanation_text.insert(tk.END, f"正确答案: {question.answer}\n\n")

        # 显示解析
        self.explanation_text.insert(tk.END, f"解析: {question.explanation}")

        self.explanation_text.config(state=tk.DISABLED)

    def previous_question(self):
        """显示上一题"""
        if self.current_question_index > 0:
            self.show_question(self.current_question_index - 1)

    def next_question(self):
        """显示下一题"""
        if self.current_question_index < len(self.current_questions) - 1:
            self.show_question(self.current_question_index + 1)
        else:
            messagebox.showinfo("提示", "已经是最后一题了！")

    def start_random_practice(self):
        """开始随机练习"""
        self.current_questions = self.all_questions.copy()
        random.shuffle(self.current_questions)
        self.show_question(0)
        messagebox.showinfo("提示", "已开始随机练习模式！")

    def show_question_type_menu(self):
        """显示题型选择菜单"""
        # 创建题型选择窗口
        type_window = tk.Toplevel(self.root)
        type_window.title("选择题型")
        type_window.geometry("300x300")
        type_window.transient(self.root)
        type_window.grab_set()

        ttk.Label(type_window, text="请选择题型:", font=("Arial", 12, "bold")).pack(pady=10)

        # 题型映射
        type_map = {
            "单选题": "SINGLE_CHOICE",
            "多选题": "MULTI_CHOICE",
            "判断题": "JUDGMENT",
            "填空题": "COMPLETION",
            "简答题": "SHORT_ANSWER",
            "编程题": "PROGRAMMING",
            "代码阅读题": "CODE_READING"
        }

        selected_type = tk.StringVar()

        for type_name in type_map.keys():
            ttk.Radiobutton(type_window, text=type_name,
                            variable=selected_type, value=type_name).pack(anchor=tk.W, padx=20, pady=5)

        def confirm_selection():
            if selected_type.get():
                type_value = type_map[selected_type.get()]
                self.practice_by_type(type_value)
                type_window.destroy()
            else:
                messagebox.showwarning("提示", "请先选择题型！")

        ttk.Button(type_window, text="确定", command=confirm_selection).pack(pady=10)

    def practice_by_type(self, question_type: str):
        """按题型练习"""
        filtered_questions = [q for q in self.all_questions if q.type == question_type]

        if not filtered_questions:
            messagebox.showwarning("提示", "该题型暂无题目！")
            return

        self.current_questions = filtered_questions
        self.show_question(0)
        messagebox.showinfo("提示", f"已切换到{self.get_type_name(question_type)}练习，共{len(filtered_questions)}题")

    def practice_by_id(self):
        """按题号练习"""
        # 创建题号选择窗口
        id_window = tk.Toplevel(self.root)
        id_window.title("按题号练习")
        id_window.geometry("300x150")
        id_window.transient(self.root)
        id_window.grab_set()

        ttk.Label(id_window, text="请输入题号(1-215):", font=("Arial", 12)).pack(pady=10)

        id_var = tk.StringVar()
        id_entry = ttk.Entry(id_window, textvariable=id_var, width=10, font=("Arial", 12))
        id_entry.pack(pady=5)

        def confirm_id():
            try:
                question_id = int(id_var.get())
                if 1 <= question_id <= len(self.all_questions):
                    # 找到对应题号的题目索引
                    for i, q in enumerate(self.all_questions):
                        if q.id == question_id:
                            self.current_questions = self.all_questions
                            self.show_question(i)
                            id_window.destroy()
                            return
                    messagebox.showerror("错误", "未找到对应题号的题目！")
                else:
                    messagebox.showerror("错误", f"题号必须在1-{len(self.all_questions)}之间！")
            except ValueError:
                messagebox.showerror("错误", "请输入有效的数字！")

        ttk.Button(id_window, text="确定", command=confirm_id).pack(pady=10)

    def start_mock_exam(self):
        """开始模拟考试"""
        if len(self.all_questions) < 50:
            messagebox.showerror("错误", "题目数量不足，无法进行模拟考试！")
            return

        # 随机选择50题
        self.current_questions = random.sample(self.all_questions, 50)
        self.show_question(0)
        messagebox.showinfo("提示", "模拟考试开始！共50题，限时60分钟。")

    def show_statistics(self):
        """显示成绩统计"""
        # 创建统计窗口
        stats_window = tk.Toplevel(self.root)
        stats_window.title("成绩统计")
        stats_window.geometry("400x400")
        stats_window.transient(self.root)

        # 总体统计
        total = self.total_attempted
        correct = self.correct_count
        rate = (correct / total * 100) if total > 0 else 0

        ttk.Label(stats_window, text="成绩统计", font=("Arial", 14, "bold")).pack(pady=10)

        stats_text = scrolledtext.ScrolledText(stats_window, wrap=tk.WORD, width=40, height=20)
        stats_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        stats_text.insert(tk.END, f"总答题数: {total}\n")
        stats_text.insert(tk.END, f"正确题数: {correct}\n")
        stats_text.insert(tk.END, f"正确率: {rate:.1f}%\n\n")

        # 按题型统计
        type_stats = {}
        correct_stats = {}

        for q in self.all_questions:
            if q.id in self.answer_history:
                q_type = q.type
                type_stats[q_type] = type_stats.get(q_type, 0) + 1
                if self.answer_history[q.id]:
                    correct_stats[q_type] = correct_stats.get(q_type, 0) + 1

        if type_stats:
            stats_text.insert(tk.END, "各题型统计:\n")
            for q_type in type_stats:
                total_type = type_stats[q_type]
                correct_type = correct_stats.get(q_type, 0)
                rate_type = (correct_type / total_type * 100) if total_type > 0 else 0
                type_name = self.get_type_name(q_type)
                stats_text.insert(tk.END, f"{type_name}: {correct_type}/{total_type} ({rate_type:.1f}%)\n")

        stats_text.config(state=tk.DISABLED)

    def review_wrong_answers(self):
        """错题回顾"""
        wrong_questions = [q for q in self.all_questions
                           if q.id in self.answer_history and not self.answer_history[q.id]]

        if not wrong_questions:
            messagebox.showinfo("提示", "暂无错题！")
            return

        self.current_questions = wrong_questions
        self.show_question(0)
        messagebox.showinfo("提示", f"已切换到错题回顾，共{len(wrong_questions)}题")

    def update_stats(self):
        """更新统计信息"""
        self.total_label.config(text=str(len(self.all_questions)))
        self.attempted_label.config(text=str(self.total_attempted))
        self.correct_label.config(text=str(self.correct_count))
        wrong_count = self.total_attempted - self.correct_count
        self.wrong_label.config(text=str(wrong_count))

        # 更新正确率
        rate = (self.correct_count / self.total_attempted * 100) if self.total_attempted > 0 else 0
        self.score_info.config(text=f"正确率: {rate:.1f}%")

        # 更新题型统计
        self.update_type_stats()

    def update_type_stats(self):
        """更新题型统计信息"""
        type_counts = {}
        for q in self.all_questions:
            q_type = q.type
            type_counts[q_type] = type_counts.get(q_type, 0) + 1

        self.type_stats_text.config(state=tk.NORMAL)
        self.type_stats_text.delete(1.0, tk.END)

        for q_type, count in type_counts.items():
            type_name = self.get_type_name(q_type)
            self.type_stats_text.insert(tk.END, f"{type_name}: {count}题\n")

        self.type_stats_text.config(state=tk.DISABLED)

    def get_type_name(self, question_type):
        """获取题型名称"""
        type_names = {
            "SINGLE_CHOICE": "单选题",
            "MULTI_CHOICE": "多选题",
            "JUDGMENT": "判断题",
            "COMPLETION": "填空题",
            "SHORT_ANSWER": "简答题",
            "PROGRAMMING": "编程题",
            "CODE_READING": "代码阅读题"
        }
        return type_names.get(question_type, "未知题型")


def main():
    """主函数"""
    root = tk.Tk()
    app = JavaExamSystemGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()