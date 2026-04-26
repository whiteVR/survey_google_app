import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

# 1. 구글 스프레드시트 연결 설정 (Secrets의 정보를 자동으로 가져옵니다)
conn = st.connection("gsheets", type=GSheetsConnection)

# 화면 기본 설정
st.set_page_config(page_title="AI 윤리 역량 설문", page_icon="📝")
st.title("📝 교사 AI 윤리 역량 설문조사")
st.write("본 설문은 교원의 AI 윤리 인식 및 교육 역량을 파악하기 위해 작성되었습니다.")

# 2. 설문 폼 구성
with st.form("survey_form", clear_on_submit=True):
    st.subheader("1. 기본 정보")
    
    col_name, col_phone = st.columns(2)
    with col_name:
        user_name = st.text_input("이름", placeholder="예: 홍길동")
    with col_phone:
        phone = st.text_input("연락처", placeholder="예: 010-0000-0000")
        
    st.write("") 

    col1, col2, col3 = st.columns(3)
    with col1:
        gender = st.radio("성별", ["여성", "남성"])
    with col2:
        school_level = st.selectbox("학교급", ["초등", "중등", "고등"])
    with col3:
        experience = st.selectbox("교직 경력", ["1~5년", "6~10년", "11~15년", "16년 이상"])

    st.divider()

    st.subheader("2. AI 윤리 역량 문항")
    st.write("각 문항에 대해 매우 그렇지 않다(1점) ~ 매우 그렇다(5점) 중 선택해 주세요.")
    
    scores = []
    for i in range(1, 11):
        score = st.slider(f"문항 {i}. 나는 교육 현장에서 AI 윤리의 중요성을 설명할 수 있다.", 1, 5, 3)
        scores.append(score)

    submitted = st.form_submit_button("설문 제출하기")

# 3. 제출 버튼이 눌렸을 때의 데이터 저장 로직
if submitted:
    if not user_name or not phone:
        st.warning("⚠️ 이름과 연락처를 모두 입력해 주세요!")
    else:
        try:
            # 방금 입력한 데이터를 하나의 행(데이터프레임)으로 만듭니다.
            new_data = pd.DataFrame([{
                "제출시간": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "이름": user_name,
                "연락처": phone,
                "성별": gender,
                "학교급": school_level,
                "경력": experience,
                **{f"문항{i+1}": s for i, s in enumerate(scores)}
            }])
            
            # 구글 시트의 기존 데이터를 읽어옵니다. (시트 탭 이름이 '시트1' 이면 "시트1"로 변경하세요)
            existing_data = conn.read(worksheet="Sheet1")
            
            # 기존 데이터 아래에 새 데이터를 이어 붙입니다.
            updated_df = pd.concat([existing_data, new_data], ignore_index=True)
            
            # 구글 시트를 업데이트(덮어쓰기) 합니다.
            conn.update(worksheet="Sheet1", data=updated_df)
            
            st.success("✅ 설문이 구글 스프레드시트에 성공적으로 저장되었습니다!")
            st.balloons() 

        except Exception as e:
            st.error(f"구글 시트 저장 중 오류가 발생했습니다: {e}")