from typing import Callable
from src.utils.prompt_loader import load_system_prompts, load_report_prompts
from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from src.utils.logger_handler import logger


@wrap_tool_call
def monitor_tool(
        # 请求的数据封装
        request: ToolCallRequest,
        # 执行的函数本身
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
) -> ToolMessage | Command:             # 工具执行的监控
    """
    监控工具调用
    
    Args:
        request: 工具调用请求
        handler: 工具处理函数
        
    Returns:
        工具执行结果
    """
    try:
        tool_name = request.tool_call.get('name', 'unknown')
        tool_args = request.tool_call.get('args', {})
        
        logger.info(f"[tool monitor]执行工具：{tool_name}")
        logger.info(f"[tool monitor]传入参数：{tool_args}")

        result = handler(request)
        logger.info(f"[tool monitor]工具{tool_name}调用成功")

        if tool_name == "fill_context_for_report":
            request.runtime.context["report"] = True

        return result
    except Exception as e:
        tool_name = request.tool_call.get('name', 'unknown')
        logger.error(f"工具{tool_name}调用失败，原因：{str(e)}")
        raise


@before_model
def log_before_model(
        state: AgentState,          # 整个Agent智能体中的状态记录
        runtime: Runtime,           # 记录了整个执行过程中的上下文信息
):         # 在模型执行前输出日志
    """
    在模型执行前输出日志
    
    Args:
        state: Agent状态
        runtime: 运行时信息
        
    Returns:
        None
    """
    try:
        logger.info(f"[log_before_model]即将调用模型，带有{len(state['messages'])}条消息。")

        if state['messages']:
            last_message = state['messages'][-1]
            logger.debug(f"[log_before_model]{type(last_message).__name__} | {last_message.content.strip()}")

        return None
    except Exception as e:
        logger.error(f"log_before_model执行失败: {str(e)}")
        return None


@dynamic_prompt                 # 每一次在生成提示词之前，调用此函数
def report_prompt_switch(request: ModelRequest):     # 动态切换提示词
    """
    动态切换提示词
    
    Args:
        request: 模型请求
        
    Returns:
        提示词内容
    """
    try:
        is_report = request.runtime.context.get("report", False)
        if is_report:               # 是报告生成场景，返回报告生成提示词内容
            return load_report_prompts()

        return load_system_prompts()
    except Exception as e:
        logger.error(f"report_prompt_switch执行失败: {str(e)}")
        # 出错时返回默认提示词
        return load_system_prompts()
