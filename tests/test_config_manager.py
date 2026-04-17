import unittest
from src.utils.config_manager import config_manager


class TestConfigManager(unittest.TestCase):
    """
    测试配置管理器
    """
    
    def test_get_config(self):
        """
        测试获取配置
        """
        rag_config = config_manager.get_config("rag")
        self.assertIsInstance(rag_config, dict)
        self.assertIn("chat_model_name", rag_config)
        
        chroma_config = config_manager.get_config("chroma")
        self.assertIsInstance(chroma_config, dict)
        self.assertIn("collection_name", chroma_config)
        
        prompts_config = config_manager.get_config("prompts")
        self.assertIsInstance(prompts_config, dict)
        self.assertIn("main_prompt_path", prompts_config)
        
        agent_config = config_manager.get_config("agent")
        self.assertIsInstance(agent_config, dict)
        self.assertIn("external_data_path", agent_config)
    
    def test_get(self):
        """
        测试获取配置项
        """
        chat_model_name = config_manager.get("rag", "chat_model_name")
        self.assertIsInstance(chat_model_name, str)
        
        collection_name = config_manager.get("chroma", "collection_name")
        self.assertIsInstance(collection_name, str)
        
        # 测试默认值
        non_existent_key = config_manager.get("rag", "non_existent_key", "default_value")
        self.assertEqual(non_existent_key, "default_value")
    
    def test_validate_config(self):
        """
        测试验证配置
        """
        # 测试有效的配置
        rag_valid = config_manager.validate_config("rag", ["chat_model_name", "embedding_model_name"])
        self.assertTrue(rag_valid)
        
        chroma_valid = config_manager.validate_config("chroma", ["collection_name", "persist_directory"])
        self.assertTrue(chroma_valid)
        
        # 测试无效的配置（缺少必需键）
        invalid_valid = config_manager.validate_config("rag", ["non_existent_key"])
        self.assertFalse(invalid_valid)


if __name__ == '__main__':
    unittest.main()
