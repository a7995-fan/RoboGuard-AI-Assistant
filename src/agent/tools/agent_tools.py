import os
from src.utils.logger_handler import logger
from langchain_core.tools import tool
from src.rag.rag_service import RagSummarizeService
import random
from src.utils.config_handler import agent_conf
from src.utils.path_tool import get_abs_path

# 全局变量
rag = RagSummarizeService()
user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010"]
month_arr = [
    "2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
    "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12"
]
external_data = {}


@tool(description="从向量存储中检索参考资料，用于回答用户问题")
def rag_summarize(query: str) -> str:
    """
    从向量存储中检索参考资料并生成总结
    
    Args:
        query: 用户查询
        
    Returns:
        总结结果
    """
    try:
        return rag.rag_summarize(query)
    except Exception as e:
        logger.error(f"rag_summarize工具执行失败: {str(e)}")
        return f"检索参考资料时发生错误: {str(e)}"


@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str) -> str:
    """
    获取指定城市的天气信息
    
    Args:
        city: 城市名称
        
    Returns:
        天气信息
    """
    try:
        # 这里应该调用真实的天气API，现在使用模拟数据
        return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"
    except Exception as e:
        logger.error(f"get_weather工具执行失败: {str(e)}")
        return f"获取天气信息时发生错误: {str(e)}"


@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:
    """
    获取用户所在城市
    
    Returns:
        城市名称
    """
    try:
        return random.choice(["深圳", "合肥", "杭州"])
    except Exception as e:
        logger.error(f"get_user_location工具执行失败: {str(e)}")
        return "获取位置信息失败"


@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:
    """
    获取用户ID
    
    Returns:
        用户ID
    """
    try:
        return random.choice(user_ids)
    except Exception as e:
        logger.error(f"get_user_id工具执行失败: {str(e)}")
        return "获取用户ID失败"


@tool(description="获取当前月份，以纯字符串形式返回")
def get_current_month() -> str:
    """
    获取当前月份
    
    Returns:
        当前月份，格式为YYYY-MM
    """
    try:
        return random.choice(month_arr)
    except Exception as e:
        logger.error(f"get_current_month工具执行失败: {str(e)}")
        return "获取月份信息失败"


def generate_external_data():
    """
    生成外部数据，格式如下：
    {
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        ...
    }
    """
    global external_data
    
    if not external_data:
        try:
            external_data_path = get_abs_path(agent_conf["external_data_path"])

            if not os.path.exists(external_data_path):
                raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")

            with open(external_data_path, "r", encoding="utf-8") as f:
                for line in f.readlines()[1:]:
                    arr: list[str] = line.strip().split(",")

                    if len(arr) < 6:
                        logger.warning(f"数据格式不正确: {line}")
                        continue

                    try:
                        user_id: str = arr[0].replace('"', "")
                        feature: str = arr[1].replace('"', "")
                        efficiency: str = arr[2].replace('"', "")
                        consumables: str = arr[3].replace('"', "")
                        comparison: str = arr[4].replace('"', "")
                        time: str = arr[5].replace('"', "")

                        if user_id not in external_data:
                            external_data[user_id] = {}

                        external_data[user_id][time] = {
                            "特征": feature,
                            "效率": efficiency,
                            "耗材": consumables,
                            "对比": comparison,
                        }
                    except Exception as e:
                        logger.warning(f"解析数据行失败: {line}, 错误: {str(e)}")
                        continue
        except Exception as e:
            logger.error(f"生成外部数据失败: {str(e)}")


@tool(description="从外部系统中获取指定用户在指定月份的使用记录，以纯字符串形式返回， 如果未检索到返回空字符串")
def fetch_external_data(user_id: str, month: str) -> str:
    """
    从外部系统中获取指定用户在指定月份的使用记录
    
    Args:
        user_id: 用户ID
        month: 月份，格式为YYYY-MM
        
    Returns:
        使用记录，如果未检索到返回空字符串
    """
    try:
        generate_external_data()

        try:
            return external_data[user_id][month]
        except KeyError:
            logger.warning(f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录数据")
            return ""
    except Exception as e:
        logger.error(f"fetch_external_data工具执行失败: {str(e)}")
        return "获取使用记录时发生错误"


@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    """
    触发中间件为报告生成场景注入上下文信息
    
    Returns:
        调用结果
    """
    try:
        return "fill_context_for_report已调用"
    except Exception as e:
        logger.error(f"fill_context_for_report工具执行失败: {str(e)}")
        return "填充报告上下文时发生错误"
