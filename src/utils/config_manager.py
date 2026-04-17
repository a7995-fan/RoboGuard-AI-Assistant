"""
配置管理模块
支持分层配置、热加载、配置验证等功能
"""
import yaml
import os
from typing import Dict, Any, Optional
from src.utils.path_tool import get_abs_path
from src.utils.logger_handler import logger


class ConfigManager:
    """
    配置管理类
    """
    def __init__(self):
        """
        初始化配置管理器
        """
        self._configs = {}
        self._config_paths = {}
        self._last_modified = {}
        
    def load_config(self, config_name: str, config_path: str) -> Dict[str, Any]:
        """
        加载配置文件
        
        Args:
            config_name: 配置名称
            config_path: 配置文件路径
            
        Returns:
            配置字典
        """
        try:
            abs_path = get_abs_path(config_path)
            with open(abs_path, "r", encoding="utf-8") as f:
                config = yaml.load(f, Loader=yaml.FullLoader)
                # print(config)
            
            self._configs[config_name] = config
            self._config_paths[config_name] = abs_path
            self._last_modified[config_name] = os.path.getmtime(abs_path)
            
            logger.info(f"加载配置文件成功: {config_name} - {abs_path}")
            return config
        except Exception as e:
            logger.error(f"加载配置文件失败: {config_name} - {str(e)}")
            raise
    
    def get_config(self, config_name: str, refresh: bool = False) -> Dict[str, Any]:
        """
        获取配置
        
        Args:
            config_name: 配置名称
            refresh: 是否刷新配置
            
        Returns:
            配置字典
        """
        if refresh or config_name not in self._configs:
            if config_name not in self._config_paths:
                raise ValueError(f"配置 {config_name} 未加载")
            return self.load_config(config_name, self._config_paths[config_name])
        
        # 检查文件是否被修改
        if config_name in self._config_paths:
            abs_path = self._config_paths[config_name]
            current_modified = os.path.getmtime(abs_path)
            if current_modified > self._last_modified.get(config_name, 0):
                logger.info(f"配置文件已修改，重新加载: {config_name}")
                return self.load_config(config_name, abs_path)

        # print(self._configs.get(config_name, {}))
        
        return self._configs.get(config_name, {})
    
    def get(self, config_name: str, key: str, default: Any = None, refresh: bool = False) -> Any:
        """
        获取配置项
        
        Args:
            config_name: 配置名称
            key: 配置键
            default: 默认值
            refresh: 是否刷新配置
            
        Returns:
            配置值
        """
        config = self.get_config(config_name, refresh)
        return config.get(key, default)
    
    def validate_config(self, config_name: str, required_keys: list) -> bool:
        """
        验证配置
        
        Args:
            config_name: 配置名称
            required_keys: 必需的配置键
            
        Returns:
            是否验证通过
        """
        config = self.get_config(config_name)
        missing_keys = [key for key in required_keys if key not in config]
        
        if missing_keys:
            logger.error(f"配置 {config_name} 缺少必需的键: {missing_keys}")
            return False
        
        logger.info(f"配置 {config_name} 验证通过")
        return True


# 全局配置管理器实例
config_manager = ConfigManager()

# 加载配置
def load_rag_config(config_path: str=None):
    """
    加载RAG配置
    """
    if config_path is None:
        config_path = "config/rag.yml"
    return config_manager.load_config("rag", config_path)

def load_chroma_config(config_path: str=None):
    """
    加载Chroma配置
    """
    if config_path is None:
        config_path = "config/chroma.yml"
    return config_manager.load_config("chroma", config_path)

def load_prompts_config(config_path: str=None):
    """
    加载提示词配置
    """
    if config_path is None:
        config_path = "config/prompts.yml"
    return config_manager.load_config("prompts", config_path)

def load_agent_config(config_path: str=None):
    """
    加载Agent配置
    """
    if config_path is None:
        config_path = "config/agent.yml"
    return config_manager.load_config("agent", config_path)


# 全局配置实例
rag_conf = load_rag_config()
chroma_conf = load_chroma_config()
prompts_conf = load_prompts_config()
agent_conf = load_agent_config()

# 验证配置
config_manager.validate_config("rag", ["chat_model_name", "embedding_model_name"])
config_manager.validate_config("chroma", ["collection_name", "persist_directory", "data_path"])
config_manager.validate_config("prompts", ["main_prompt_path", "rag_summarize_prompt_path"])
config_manager.validate_config("agent", ["external_data_path"])


if __name__ == '__main__':
    # 测试配置管理
    print("RAG配置:", config_manager.get_config("rag"))
    # print("Chroma配置:", config_manager.get_config("chroma"))
    # print("提示词配置:", config_manager.get_config("prompts"))
    # print("Agent配置:", config_manager.get_config("agent"))
    
    # # 测试获取配置项
    # print("聊天模型名称:", config_manager.get("rag", "chat_model_name"))
    # print("向量存储路径:", config_manager.get("chroma", "persist_directory"))
