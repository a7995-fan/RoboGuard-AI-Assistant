from src.utils.config_handler import prompts_conf
from src.utils.path_tool import get_abs_path
from src.utils.logger_handler import logger


def load_system_prompts():
    """
    加载系统提示词
    
    Returns:
        提示词内容
    """
    try:
        try:
            system_prompt_path = get_abs_path(prompts_conf["main_prompt_path"])
        except KeyError as e:
            logger.error(f"[load_system_prompts]在yaml配置项中没有main_prompt_path配置项")
            raise e

        try:
            with open(system_prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"[load_system_prompts]解析系统提示词出错，{str(e)}")
            raise e
    except Exception as e:
        logger.error(f"加载系统提示词失败: {str(e)}")
        return "你是一个智能助手，帮助用户解决问题。"


def load_rag_prompts():
    """
    加载RAG提示词
    
    Returns:
        提示词内容
    """
    try:
        try:
            rag_prompt_path = get_abs_path(prompts_conf["rag_summarize_prompt_path"])
        except KeyError as e:
            logger.error(f"[load_rag_prompts]在yaml配置项中没有rag_summarize_prompt_path配置项")
            raise e

        try:
            with open(rag_prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"[load_rag_prompts]解析RAG总结提示词出错，{str(e)}")
            raise e
    except Exception as e:
        logger.error(f"加载RAG提示词失败: {str(e)}")
        return "请根据参考资料回答用户问题：\n{{context}}\n\n用户问题：{{input}}"


def load_report_prompts():
    """
    加载报告提示词
    
    Returns:
        提示词内容
    """
    try:
        try:
            report_prompt_path = get_abs_path(prompts_conf["report_prompt_path"])
        except KeyError as e:
            logger.error(f"[load_report_prompts]在yaml配置项中没有report_prompt_path配置项")
            raise e

        try:
            with open(report_prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"[load_report_prompts]解析报告生成提示词出错，{str(e)}")
            raise e
    except Exception as e:
        logger.error(f"加载报告提示词失败: {str(e)}")
        return "请根据用户的使用记录生成一份详细的使用报告：\n{{context}}"


if __name__ == '__main__':
    print(load_report_prompts())
