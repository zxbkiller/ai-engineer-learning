"""日志工具模块"""
import sys
from datetime import datetime
from typing import Any


class ColoredLogger:
    """带颜色的日志输出"""

    # 颜色代码
    COLORS = {
        "RESEARCH": "\033[96m",      # 青色
        "WRITING": "\033[92m",        # 绿色
        "REVIEW": "\033[93m",         # 黄色
        "POLISHING": "\033[95m",      # 紫色
        "SYSTEM": "\033[94m",         # 蓝色
        "ERROR": "\033[91m",          # 红色
        "ENDC": "\033[0m",            # 重置
        "BOLD": "\033[1m",            # 粗体
    }

    @staticmethod
    def print_agent_start(agent_name: str, inputs: dict):
        """打印Agent开始执行的日志"""
        color = ColoredLogger.COLORS.get(agent_name.upper(), "")
        reset = ColoredLogger.COLORS["ENDC"]

        print(f"\n{'=' * 60}")
        print(f"{color}▶ {agent_name} Agent 开始执行{reset}")
        print(f"{'─' * 60}")

        # 打印关键输入参数
        print(f"{ColoredLogger.COLORS['BOLD']}【输入参数】{reset}")
        for key, value in inputs.items():
            if value is None:
                print(f"  • {key}: None")
            elif isinstance(value, str):
                # 不截断，全量输出
                print(f"  • {key}:")
                for line in value.split('\n'):
                    print(f"    {line}")
            elif isinstance(value, dict):
                print(f"  • {key}: {ColoredLogger._format_dict(value)}")
            elif isinstance(value, bool):
                print(f"  • {key}: {value}")
            elif isinstance(value, int):
                print(f"  • {key}: {value}")
            else:
                print(f"  • {key}: {type(value).__name__}")

    @staticmethod
    def _format_dict(d: dict, max_depth: int = 2, current_depth: int = 0) -> str:
        """格式化字典为字符串"""
        if current_depth >= max_depth:
            return "{...}"

        items = []
        for key, value in d.items():
            if value is None:
                items.append(f"{key}: None")
            elif isinstance(value, str):
                # 不截断，全量输出
                display = value
                items.append(f"{key}: {display}")
            elif isinstance(value, dict):
                items.append(f"{key}: {ColoredLogger._format_dict(value, max_depth, current_depth + 1)}")
            elif isinstance(value, list):
                items.append(f"{key}: [{len(value)} items]")
            else:
                items.append(f"{key}: {value}")

        return "{" + ", ".join(items) + "}"

    @staticmethod
    def print_agent_end(agent_name: str, outputs: dict):
        """打印Agent执行完成的日志"""
        color = ColoredLogger.COLORS.get(agent_name.upper(), "")
        reset = ColoredLogger.COLORS["ENDC"]

        print(f"\n{color}✓ {agent_name} Agent 执行完成{reset}")
        print(f"{'─' * 60}")

        # 打印关键输出参数
        print(f"{ColoredLogger.COLORS['BOLD']}【输出参数】{reset}")
        for key, value in outputs.items():
            if value is None:
                print(f"  • {key}: None")
            elif isinstance(value, str):
                # 不截断，全量输出
                print(f"  • {key}:")
                for line in value.split('\n'):
                    print(f"    {line}")
            elif isinstance(value, dict):
                print(f"  • {key}: {ColoredLogger._format_dict(value)}")
            elif isinstance(value, bool):
                print(f"  • {key}: {value}")
            elif isinstance(value, int):
                print(f"  • {key}: {value}")
            else:
                print(f"  • {key}: {type(value).__name__}")

        print(f"{'=' * 60}\n")

    @staticmethod
    def print_progress(message: str, level: str = "INFO"):
        """打印进度信息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = ColoredLogger.COLORS.get(level.upper(), "")
        reset = ColoredLogger.COLORS["ENDC"]

        print(f"{color}[{timestamp}] {level}: {message}{reset}")

    @staticmethod
    def print_workflow_start():
        """打印工作流开始"""
        color = ColoredLogger.COLORS["SYSTEM"]
        reset = ColoredLogger.COLORS["ENDC"]
        bold = ColoredLogger.COLORS["BOLD"]

        print(f"\n{color}{bold}" + "=" * 60)
        print("  🚀 多代理文章自动编写系统启动")
        print(f"  Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60 + f"{reset}\n")

    @staticmethod
    def print_workflow_end():
        """打印工作流结束"""
        color = ColoredLogger.COLORS["SYSTEM"]
        reset = ColoredLogger.COLORS["ENDC"]
        bold = ColoredLogger.COLORS["BOLD"]

        print(f"\n{color}{bold}" + "=" * 60)
        print("  ✅ 工作流执行完成")
        print(f"  Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60 + f"{reset}\n")


logger = ColoredLogger()