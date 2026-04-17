"""
为整个工程提供统一的绝对路径
"""
import os


def get_project_root() -> str:
    """
    获取工程所在的根目录
    
    Returns:
        字符串根目录
    """
    try:
        # 当前文件的绝对路径
        current_file = os.path.abspath(__file__)
        # 获取工程的根目录，先获取文件所在的文件夹绝对路径
        current_dir = os.path.dirname(current_file)
        # 获取工程根目录（向上两级，因为当前文件在src/utils/目录下）
        project_root = os.path.dirname(os.path.dirname(current_dir))
        # print(project_root)

        return project_root
    except Exception as e:
        # 避免循环导入，直接打印错误
        print(f"获取项目根目录失败: {str(e)}")
        # 返回当前目录作为 fallback
        return os.getcwd()


def get_abs_path(relative_path: str) -> str:
    """
    传递相对路径，得到绝对路径
    
    Args:
        relative_path: 相对路径
        
    Returns:
        绝对路径
    """
    try:
        project_root = get_project_root()
        return os.path.join(project_root, relative_path)
    except Exception as e:
        # 避免循环导入，直接打印错误
        print(f"获取绝对路径失败: {str(e)}")
        # 返回相对路径作为 fallback
        return relative_path


if __name__ == '__main__':
    print(get_abs_path("config/config.txt"))
