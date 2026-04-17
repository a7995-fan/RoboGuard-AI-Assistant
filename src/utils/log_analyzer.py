"""
日志分析工具
用于分析日志文件并生成统计报告
"""
import os
import re
from datetime import datetime
from collections import Counter, defaultdict
from src.utils.path_tool import get_abs_path
from src.utils.logger_handler import logger


class LogAnalyzer:
    """
    日志分析器
    """
    def __init__(self, log_dir: str = "logs"):
        """
        初始化日志分析器
        
        Args:
            log_dir: 日志目录
        """
        self.log_dir = get_abs_path(log_dir)
        self.log_pattern = re.compile(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) - (\w+) - (\w+) - (\w+\.py):(\d+) - (.*)$')
    
    def get_log_files(self) -> list:
        """
        获取日志文件列表
        
        Returns:
            日志文件列表
        """
        log_files = []
        try:
            for file in os.listdir(self.log_dir):
                if file.endswith('.log'):
                    log_files.append(os.path.join(self.log_dir, file))
            return log_files
        except Exception as e:
            logger.error(f"获取日志文件失败: {str(e)}")
            return []
    
    def parse_log_file(self, log_file: str) -> list:
        """
        解析日志文件
        
        Args:
            log_file: 日志文件路径
            
        Returns:
            日志记录列表
        """
        logs = []
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    match = self.log_pattern.match(line.strip())
                    if match:
                        timestamp_str, name, level, file, line_num, message = match.groups()
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S,%f')
                        logs.append({
                            'timestamp': timestamp,
                            'name': name,
                            'level': level,
                            'file': file,
                            'line': int(line_num),
                            'message': message
                        })
            return logs
        except Exception as e:
            logger.error(f"解析日志文件失败: {str(e)}")
            return []
    
    def analyze_logs(self, logs: list) -> dict:
        """
        分析日志
        
        Args:
            logs: 日志记录列表
            
        Returns:
            分析结果
        """
        analysis = {
            'total_logs': len(logs),
            'level_distribution': Counter(),
            'file_distribution': Counter(),
            'error_messages': [],
            'time_series': defaultdict(int),
            'top_errors': Counter()
        }
        
        for log in logs:
            # 级别分布
            analysis['level_distribution'][log['level']] += 1
            
            # 文件分布
            analysis['file_distribution'][log['file']] += 1
            
            # 错误信息
            if log['level'] == 'ERROR':
                analysis['error_messages'].append({
                    'timestamp': log['timestamp'],
                    'file': log['file'],
                    'line': log['line'],
                    'message': log['message']
                })
                # 提取错误信息关键词
                error_key = log['message'].split(':')[0] if ':' in log['message'] else log['message']
                analysis['top_errors'][error_key] += 1
            
            # 时间序列
            hour_key = log['timestamp'].strftime('%Y-%m-%d %H:00')
            analysis['time_series'][hour_key] += 1
        
        return analysis
    
    def generate_report(self) -> dict:
        """
        生成报告
        
        Returns:
            报告结果
        """
        all_logs = []
        log_files = self.get_log_files()
        
        for log_file in log_files:
            logs = self.parse_log_file(log_file)
            all_logs.extend(logs)
        
        if not all_logs:
            return {'error': '没有找到日志文件或日志文件为空'}
        
        analysis = self.analyze_logs(all_logs)
        
        report = {
            'summary': {
                'total_logs': analysis['total_logs'],
                'total_errors': len(analysis['error_messages']),
                'log_files': len(log_files)
            },
            'level_distribution': dict(analysis['level_distribution']),
            'file_distribution': dict(analysis['file_distribution']),
            'top_errors': dict(analysis['top_errors'].most_common(10)),
            'time_series': dict(analysis['time_series']),
            'recent_errors': analysis['error_messages'][-10:]  # 最近10个错误
        }
        
        return report
    
    def print_report(self, report: dict):
        """
        打印报告
        
        Args:
            report: 报告结果
        """
        if 'error' in report:
            print(f"错误: {report['error']}")
            return
        
        print("===== 日志分析报告 =====")
        print(f"总日志数: {report['summary']['total_logs']}")
        print(f"总错误数: {report['summary']['total_errors']}")
        print(f"日志文件数: {report['summary']['log_files']}")
        print("\n级别分布:")
        for level, count in report['level_distribution'].items():
            print(f"  {level}: {count}")
        print("\n文件分布:")
        for file, count in sorted(report['file_distribution'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {file}: {count}")
        print("\nTop 10 错误:")
        for error, count in report['top_errors'].items():
            print(f"  {error}: {count}")
        print("\n最近10个错误:")
        for error in report['recent_errors']:
            print(f"  {error['timestamp']} - {error['file']}:{error['line']} - {error['message']}")
        print("=====================")


if __name__ == '__main__':
    analyzer = LogAnalyzer()
    report = analyzer.generate_report()
    analyzer.print_report(report)
