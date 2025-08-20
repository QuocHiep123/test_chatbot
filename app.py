# app.py

import streamlit as st
import google.generativeai as genai
import time

# --- CẤU HÌNH BAN ĐẦU ---

# Thiết lập tiêu đề và icon cho trang web
st.set_page_config(
    page_title="Trợ lý Gemini",
    page_icon="✨"
)

# Thêm CSS tùy chỉnh để giao diện đẹp hơn
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        border-radius: 50px;
    }
    .stTextInput>div>div>input {
        border-radius: 50px;
    }
</style>
""", unsafe_allow_html=True)


# Lấy API key từ file secrets của Streamlit
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    st.error("⚠️ Vui lòng cung cấp GEMINI_API_KEY trong file .streamlit/secrets.toml")
    st.stop()
except Exception as e:
    st.error(f"Lỗi khi cấu hình API: {e}")
    st.stop()


# --- KHỞI TẠO MÔ HÌNH ---

# Chọn model của Gemini. 
# 'gemini-1.5-flash-latest' là một model nhanh và hiệu quả cho các tác vụ trò chuyện.
model = genai.GenerativeModel('gemini-2.0-flash')


# --- GIAO DIỆN NGƯỜI DÙNG (UI) ---

st.title("🤖 Chatbot với Gemini")
st.caption("Xây dựng bởi Streamlit và Google Gemini API")

# Khởi tạo lịch sử trò chuyện trong session state
# Điều này giúp ứng dụng "nhớ" các tin nhắn trước đó trong một phiên làm việc
if "messages" not in st.session_state:
    st.session_state.messages = []

# Hiển thị các tin nhắn đã có trong lịch sử
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Tạo ô nhập liệu cho người dùng
prompt = st.chat_input("Bạn muốn hỏi gì?")

if prompt:
    # 1. Hiển thị câu hỏi của người dùng ngay lập tức
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Tạo một placeholder để hiển thị câu trả lời của AI
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # 3. Hiển thị hiệu ứng "đang gõ..."
        with st.spinner("Gemini đang suy nghĩ..."):
            try:
                # 4. Gọi API của Gemini để lấy câu trả lời
                # Chúng ta sẽ sử dụng stream=True để nhận phản hồi theo từng phần
                responses = model.generate_content(prompt, stream=True)
                
                # 5. Hiển thị câu trả lời một cách mượt mà (typing effect)
                for response in responses:
                    # Nối từng phần của câu trả lời lại
                    full_response += response.text
                    # Thêm một chút độ trễ để tạo hiệu ứng tự nhiên
                    time.sleep(0.02)
                    # Cập nhật nội dung trong placeholder
                    message_placeholder.markdown(full_response + "▌") # Thêm con trỏ nhấp nháy
                
                # Cập nhật lần cuối để bỏ con trỏ
                message_placeholder.markdown(full_response)

            except Exception as e:
                st.error(f"Đã xảy ra lỗi: {e}")
                full_response = f"Xin lỗi, đã có lỗi xảy ra: {e}"

    # 6. Thêm câu trả lời hoàn chỉnh của AI vào lịch sử trò chuyện
    st.session_state.messages.append({"role": "assistant", "content": full_response})