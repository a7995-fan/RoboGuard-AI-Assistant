"""
配置文件处理模块
"""
from src.utils.config_manager import (
    config_manager, load_rag_config, load_chroma_config, 
    load_prompts_config, load_agent_config,
    rag_conf, chroma_conf, prompts_conf, agent_conf
)

# 导出配置管理器和配置实例
__all__ = [
    'config_manager',
    'rag_conf',
    'chroma_conf',
    'prompts_conf',
    'agent_conf',
    'load_rag_config',
    'load_chroma_config',
    'load_prompts_config',
    'load_agent_config'
]


if __name__ == '__main__':
    print(rag_conf.get("chat_model_name", "未找到配置"))
