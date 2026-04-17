import time
import streamlit as st
from src.agent.react_agent import ReactAgent
from src.utils.logger_handler import logger

# 设置页面配置
st.set_page_config(
    page_title="智扫通机器人智能客服",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 全局样式 */
    * {
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #333333;
        background-color: #f5f7fa;
        line-height: 1.6;
    }
    
    /* 主容器 */
    .main-container {
        max-width: 900px;
        margin: 0 auto;
        padding: 20px;
    }
    
    /* 标题样式 */
    h1 {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        color: #2c3e50 !important;
        margin-bottom: 20px !important;
        text-align: center;
    }
    
    h3 {
        font-size: 1.5rem !important;
        font-weight: 600 !important;
        color: #34495e !important;
        margin-bottom: 15px !important;
    }
    
    /* 分隔线 */
    hr {
        border-top: 2px solid #e8e8e8 !important;
        margin: 30px 0 !important;
    }
    
    /* 聊天容器 */
    .chat-container {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    
    /* 消息容器 */
    [data-testid="stChatMessage"] {
        margin-bottom: 15px !important;
        border-radius: 18px !important;
        padding: 15px 20px !important;
        max-width: 75% !important;
    }
    
    /* 用户消息 */
    [data-testid="stChatMessage"].stChatMessageUser {
        background-color: #e3f2fd !important;
        color: #0d47a1 !important;
        border-radius: 18px 18px 4px 18px !important;
        box-shadow: 0 2px 4px rgba(21, 101, 192, 0.1) !important;
        font-weight: 500 !important;
        font-size: 1rem !important;
        line-height: 1.5 !important;
    }
    
    /* 助手消息 */
    [data-testid="stChatMessage"].stChatMessage {
        background-color: #f1f5f9 !important;
        color: #1e293b !important;
        border-radius: 18px 18px 18px 4px !important;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05) !important;
        font-size: 1rem !important;
        line-height: 1.5 !important;
    }
    
    /* 消息文本 */
    [data-testid="stChatMessage"] p {
        color: inherit !important;
        margin: 0 !important;
        font-size: 1rem !important;
        line-height: 1.5 !important;
    }
    
    /* 消息时间 */
    .message-time {
        font-size: 0.75rem;
        color: #94a3b8;
        margin-top: 8px;
        text-align: right;
        font-style: italic;
    }
    
    /* 侧边栏样式 */
    .sidebar-title {
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 15px;
        color: #2c3e50;
        border-bottom: 2px solid #e8e8e8;
        padding-bottom: 8px;
    }
    
    .sidebar-item {
        margin-bottom: 10px;
    }
    
    /* 欢迎消息 */
    .welcome-message {
        background: linear-gradient(135deg, #f0f8ff 0%, #e6f7ff 100%);
        color: #2c3e50;
        border-radius: 12px;
        padding: 25px;
        margin-bottom: 30px;
        border-left: 4px solid #1890ff;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    
    .welcome-message h3 {
        color: #1890ff !important;
        margin-bottom: 15px !important;
    }
    
    .welcome-message p {
        margin-bottom: 10px !important;
        color: #4a5568 !important;
        font-size: 1rem !important;
    }
    
    .welcome-message ul {
        margin-left: 20px !important;
        margin-bottom: 15px !important;
    }
    
    .welcome-message li {
        margin-bottom: 5px !important;
        color: #4a5568 !important;
        font-size: 1rem !important;
    }
    
    /* 聊天输入框 */
    .stTextInput > div > div > input {
        color: #333333 !important;
        background-color: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 25px !important;
        padding: 12px 20px !important;
        font-size: 1rem !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #1890ff !important;
        box-shadow: 0 0 0 3px rgba(24, 144, 255, 0.1) !important;
    }
    
    /* 按钮样式 */
    .stButton > button {
        color: #ffffff !important;
        background-color: #1890ff !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 2px 4px rgba(24, 144, 255, 0.2);
    }
    
    .stButton > button:hover {
        background-color: #40a9ff !important;
        box-shadow: 0 4px 8px rgba(24, 144, 255, 0.3) !important;
        transform: translateY(-1px);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* 常见问题按钮 */
    .stButton > button[data-testid="stButton"] {
        background-color: #f8fafc !important;
        color: #334155 !important;
        border: 1px solid #e2e8f0 !important;
        margin-bottom: 8px;
        text-align: left;
        padding: 12px !important;
        border-radius: 8px !important;
    }
    
    .stButton > button[data-testid="stButton"]:hover {
        background-color: #f1f5f9 !important;
        border-color: #cbd5e1 !important;
    }
    
    /* 侧边栏 */
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
    }
    
    /* 加载动画 */
    .stSpinner {
        color: #1890ff !important;
    }
    
    /* 响应时间 */
    .message-time {
        font-size: 0.75rem;
        color: #94a3b8;
        margin-top: 8px;
        text-align: right;
        font-style: italic;
    }
    
    /* 确保历史消息区域的样式 */
    [data-testid="stVerticalBlock"] {
        background-color: #f5f7fa !important;
    }
    
    /* 确保所有文本元素都有足够的对比度 */
    * {
        color: #333333 !important;
    }
    
    /* 覆盖Streamlit的默认样式 */
    .st-emotion-cache-13ln4jf {
        background-color: #f5f7fa !important;
    }
    
    .st-emotion-cache-1c7y2kd {
        background-color: #f5f7fa !important;
    }
    
    /* 移动设备适配 */
    @media (max-width: 768px) {
        .main-container {
            padding: 10px;
        }
        
        h1 {
            font-size: 2rem !important;
        }
        
        [data-testid="stChatMessage"] {
            max-width: 85% !important;
            padding: 12px 16px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# 主容器
with st.container():
    # 标题
    st.title("🤖 智扫通机器人智能客服")
    st.divider()

    # 欢迎消息
    if "message" not in st.session_state or len(st.session_state["message"]) == 0:
        with st.container():
            st.markdown("""
            <div class="welcome-message">
                <h3>欢迎使用智扫通机器人智能客服！</h3>
                <p>我是您的智能助手，可以回答关于扫地机器人的各种问题，包括：</p>
                <ul>
                    <li>产品推荐和选购指南</li>
                    <li>使用方法和维护保养</li>
                    <li>故障排除和常见问题</li>
                    <li>使用报告生成</li>
                </ul>
                <p>请输入您的问题，我会尽快为您解答！</p>
            </div>
            """, unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.markdown("<div class='sidebar-title'>功能选项</div>", unsafe_allow_html=True)
    
    # 清除对话历史
    if st.button("🧹 清除对话历史"):
        if "agent" in st.session_state:
            st.session_state["agent"].clear_history()
            st.session_state["message"] = []
            st.success("对话历史已清除")
            st.rerun()
    
    # 常见问题
    st.markdown("<div class='sidebar-title'>常见问题</div>", unsafe_allow_html=True)
    common_questions = [
        "小户型适合哪些扫地机器人？",
        "扫地机器人如何维护保养？",
        "扫地机器人常见故障及解决方法",
        "如何选择适合自己的扫地机器人？"
    ]
    
    for i, question in enumerate(common_questions):
        if st.button(f"Q{i+1}: {question}", key=f"faq_{i}"):
            st.session_state["question"] = question
            # 触发用户输入
            st.rerun()

# 初始化智能体
if "agent" not in st.session_state:
    try:
        st.session_state["agent"] = ReactAgent()
    except Exception as e:
        logger.error(f"初始化智能体失败: {str(e)}")
        st.error(f"初始化智能体失败: {str(e)}")

# 初始化对话历史
if "message" not in st.session_state:
    st.session_state["message"] = []

# 显示对话历史
for message in st.session_state["message"]:
    with st.container():
        if message["role"] == "user":
            st.chat_message("user").write(message["content"])
        else:
            st.chat_message("assistant").write(message["content"])

# 用户输入
prompt = st.chat_input("请输入您的问题...")

# 处理常见问题点击
if "question" in st.session_state:
    prompt = st.session_state["question"]
    del st.session_state["question"]

if prompt:
    # 显示用户输入
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    # 处理响应
    response_messages = []
    with st.spinner("智能客服思考中..."):
        start_time = time.time()
        try:
            res_stream = st.session_state["agent"].execute_stream(prompt)

            def capture(generator, cache_list):
                for chunk in generator:
                    cache_list.append(chunk)
                    for char in chunk:
                        time.sleep(0.01)
                        yield char

            # 显示助手响应
            st.chat_message("assistant").write_stream(capture(res_stream, response_messages))
            if response_messages:
                response_content = response_messages[-1]
                st.session_state["message"].append({"role": "assistant", "content": response_content})
                
                # 显示响应时间
                response_time = time.time() - start_time
                st.markdown(f"<div class='message-time'>响应时间: {response_time:.2f}秒</div>", unsafe_allow_html=True)
        except Exception as e:
            logger.error(f"处理用户请求失败: {str(e)}")
            error_message = f"处理请求时发生错误: {str(e)}"
            st.chat_message("assistant").write(error_message)
            st.session_state["message"].append({"role": "assistant", "content": error_message})
        finally:
            st.rerun()
