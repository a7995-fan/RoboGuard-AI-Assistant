import streamlit as st
from src.utils.log_analyzer import LogAnalyzer
import plotly.express as px
import pandas as pd

# 设置页面配置
st.set_page_config(
    page_title="日志监控仪表板",
    page_icon="📊",
    layout="wide"
)

# 标题
st.title("📊 日志监控仪表板")
st.divider()

# 创建日志分析器
analyzer = LogAnalyzer()

# 生成报告
report = analyzer.generate_report()

# 显示报告
if 'error' in report:
    st.error(report['error'])
else:
    # 摘要信息
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总日志数", report['summary']['total_logs'])
    with col2:
        st.metric("总错误数", report['summary']['total_errors'])
    with col3:
        st.metric("日志文件数", report['summary']['log_files'])
    
    # 级别分布
    st.subheader("日志级别分布")
    level_df = pd.DataFrame(
        list(report['level_distribution'].items()),
        columns=['Level', 'Count']
    )
    fig = px.pie(level_df, values='Count', names='Level', title='日志级别分布')
    st.plotly_chart(fig, use_container_width=True)
    
    # 文件分布
    st.subheader("文件分布")
    file_df = pd.DataFrame(
        sorted(report['file_distribution'].items(), key=lambda x: x[1], reverse=True),
        columns=['File', 'Count']
    )
    fig = px.bar(file_df, x='File', y='Count', title='文件分布')
    st.plotly_chart(fig, use_container_width=True)
    
    # Top 10 错误
    st.subheader("Top 10 错误")
    error_df = pd.DataFrame(
        report['top_errors'].items(),
        columns=['Error', 'Count']
    )
    fig = px.bar(error_df, x='Error', y='Count', title='Top 10 错误')
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)
    
    # 最近10个错误
    st.subheader("最近10个错误")
    if report['recent_errors']:
        error_list = []
        for error in report['recent_errors']:
            error_list.append({
                '时间': error['timestamp'],
                '文件': error['file'],
                '行号': error['line'],
                '消息': error['message']
            })
        error_df = pd.DataFrame(error_list)
        st.dataframe(error_df, use_container_width=True)
    else:
        st.info("没有错误信息")
    
    # 时间序列
    st.subheader("时间序列分析")
    time_df = pd.DataFrame(
        report['time_series'].items(),
        columns=['Time', 'Count']
    )
    time_df['Time'] = pd.to_datetime(time_df['Time'])
    time_df = time_df.sort_values('Time')
    fig = px.line(time_df, x='Time', y='Count', title='日志时间序列')
    st.plotly_chart(fig, use_container_width=True)

# 侧边栏
with st.sidebar:
    st.header("功能选项")
    if st.button("刷新报告"):
        st.rerun()
    st.markdown("\n**说明：**")
    st.markdown("- 本仪表板用于监控系统日志")
    st.markdown("- 显示日志级别分布、文件分布、错误统计等信息")
    st.markdown("- 帮助您快速发现系统问题")
