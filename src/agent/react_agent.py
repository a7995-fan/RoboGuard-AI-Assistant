from langchain.agents import create_agent
from src.model.factory import chat_model
from src.utils.prompt_loader import load_system_prompts
from src.agent.tools.agent_tools import (
    rag_summarize, get_weather, get_user_location, get_user_id,
    get_current_month, fetch_external_data, fill_context_for_report
)
from src.agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch
from src.utils.logger_handler import logger


class ReactAgent:
    def __init__(self):
        try:
            self.agent = create_agent(
                model=chat_model,
                system_prompt=load_system_prompts(),
                tools=[
                    rag_summarize, get_weather, get_user_location, get_user_id,
                    get_current_month, fetch_external_data, fill_context_for_report
                ],
                middleware=[monitor_tool, log_before_model, report_prompt_switch],
            )
            # 初始化对话历史
            self.conversation_history = []
            # 设置对话历史最大长度
            self.max_history_length = 10  # 保留最近10轮对话
        except Exception as e:
            logger.error(f"初始化ReactAgent失败: {str(e)}")
            raise

    def execute_stream(self, query: str):
        """
        执行流式查询
        
        Args:
            query: 用户查询
            
        Yields:
            生成的响应文本
        """
        try:
            # 添加用户查询到对话历史
            self.conversation_history.append({"role": "user", "content": query})
            
            # 构建输入消息，包含对话历史
            input_dict = {
                "messages": self.conversation_history.copy()
            }

            # 第三个参数context就是上下文runtime中的信息，就是我们做提示词切换的标记
            response_content = ""
            for chunk in self.agent.stream(
                input_dict, 
                stream_mode="values", 
                context={"report": False}
            ):
                latest_message = chunk["messages"][-1]
                if latest_message.content:
                    response_content += latest_message.content.strip() + "\n"
                    yield latest_message.content.strip() + "\n"
            
            # 添加助手响应到对话历史
            self.conversation_history.append({"role": "assistant", "content": response_content})
            
            # 限制对话历史长度
            if len(self.conversation_history) > self.max_history_length:
                # 保留系统消息（如果有）和最近的对话
                self.conversation_history = self.conversation_history[-self.max_history_length:]
                
        except Exception as e:
            logger.error(f"执行查询失败: {str(e)}")
            error_message = f"执行查询时发生错误: {str(e)}"
            # 添加错误消息到对话历史
            self.conversation_history.append({"role": "assistant", "content": error_message})
            yield error_message

    def clear_history(self):
        """
        清除对话历史
        """
        self.conversation_history = []
        logger.info("对话历史已清除")


if __name__ == '__main__':
    agent = ReactAgent()

    # 测试多轮对话
    queries = [
        "你好，我想了解一下扫地机器人",
        "小户型适合哪些扫地机器人？",
        "它们的价格大概是多少？"
    ]
    
    for query in queries:
        print(f"用户: {query}")
        print("助手: ", end="")
        for chunk in agent.execute_stream(query):
            print(chunk, end="", flush=True)
        print("\n" + "-"*50 + "\n")
