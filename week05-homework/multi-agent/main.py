"""多代理文章自动编写系统入口"""
from graph.workflow import create_article_workflow
from state.schema import AgentState
from tools.logger import logger


def run_article_system(user_request: str) -> dict:
    # 打印工作流开始
    logger.print_workflow_start()

    initial_state: AgentState = {
        "user_request": user_request,
        "iteration": 0,
        "research_data": None,
        "draft": None,
        "review_result": None,
        "final_article": None,
        "execution_log": [],
        "error_log": [],
        "needs_research": False
    }

    workflow = create_article_workflow()
    result = workflow.invoke(initial_state)

    # 打印工作流结束
    logger.print_workflow_end()

    return {
        "user_request": user_request,
        "final_article": result.get("final_article", ""),
        "execution_log": result.get("execution_log", []),
        "error_log": result.get("error_log", [])
    }


def format_output(result: dict) -> str:
    output = []
    output.append("=" * 60)
    output.append("多代理文章自动编写系统")
    output.append("=" * 60)
    output.append(f"\n【用户请求】{result['user_request']}")
    output.append("\n【最终文章】")
    output.append(result.get("final_article", ""))
    output.append("\n" + "=" * 60)
    output.append("【执行过程记录】")
    output.append("=" * 60)

    for log in result.get("execution_log", []):
        output.append(f"[{log.get('timestamp', '')}] {log.get('agent', '')} - {log.get('action', '')}: {log.get('details', '')}")

    return "\n".join(output)


def main():
    print("欢迎使用多代理文章自动编写系统")
    print("请输入您的写作需求（或输入'quit'退出）\n")

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() in ["quit", "exit", "q"]:
            print("感谢使用！")
            break
        if not user_input:
            print("请输入有效的写作需求\n")
            continue
        print("\n正在处理，请稍候...\n")
        try:
            result = run_article_system(user_input)
            print(format_output(result))
            print("\n")
        except Exception as e:
            print(f"错误：{str(e)}\n")


if __name__ == "__main__":
    main()