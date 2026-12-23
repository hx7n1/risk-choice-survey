
import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import json

# -------------------------
# 기본 설정
# -------------------------
st.set_page_config(
    page_title="RISK & CHOICE",
    page_icon="📊",
    layout="centered"
)

st.markdown("""
<style>
.main {
    max-width: 900px;
    margin: auto;
}
h1 {
    font-weight: 800;
}
.question-box {
    padding: 15px;
    border-radius: 12px;
    background-color: rgba(128,128,128,0.08);
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# 데이터베이스
# -------------------------
conn = sqlite3.connect(
    "survey.db",
    check_same_thread=False
)

conn.execute("""
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    grade TEXT,
    answers TEXT,
    score INTEGER,
    created_at TEXT
)
""")
conn.commit()

# -------------------------
# 설문 문항
# -------------------------
questions = [
    {
        "title": "20만 원을 받는다면?",
        "options": [
            "A. 20만 원 확실히 받기",
            "B. 50% 확률로 40만 원 받기",
            "C. 25% 확률로 80만 원 받기"
        ]
    },
    {
        "title": "40만 원을 받는다면?",
        "options": [
            "A. 40만 원 확실히 받기",
            "B. 50% 확률로 80만 원 받기",
            "C. 20% 확률로 200만 원 받기"
        ]
    },
    {
        "title": "10만 원을 받는다면?",
        "options": [
            "A. 10만 원 확실히 받기",
            "B. 25% 확률로 40만 원 받기",
            "C. 10% 확률로 100만 원 받기"
        ]
    },
    {
        "title": "50만 원을 받는다면?",
        "options": [
            "A. 50만 원 확실히 받기",
            "B. 50% 확률로 100만 원 받기",
            "C. 10% 확률로 500만 원 받기"
        ]
    },
    {
        "title": "100만 원을 받는다면?",
        "options": [
            "A. 100만 원 확실히 받기",
            "B. 25% 확률로 400만 원 받기",
            "C. 5% 확률로 2,000만 원 받기"
        ]
    },
    {
        "title": "30만 원을 받는다면?",
        "options": [
            "A. 30만 원 확실히 받기",
            "B. 50% 확률로 60만 원 받기",
            "C. 10% 확률로 300만 원 받기"
        ]
    },
    {
        "title": "70만 원을 받는다면?",
        "options": [
            "A. 70만 원 확실히 받기",
            "B. 25% 확률로 280만 원 받기",
            "C. 10% 확률로 700만 원 받기"
        ]
    },
    {
        "title": "15만 원을 받는다면?",
        "options": [
            "A. 15만 원 확실히 받기",
            "B. 50% 확률로 30만 원 받기",
            "C. 5% 확률로 300만 원 받기"
        ]
    },
    {
        "title": "200만 원을 받는다면?",
        "options": [
            "A. 200만 원 확실히 받기",
            "B. 20% 확률로 1,000만 원 받기",
            "C. 10% 확률로 2,000만 원 받기"
        ]
    },
    {
        "title": "50만 원을 받는다면?",
        "options": [
            "A. 50만 원 확실히 받기",
            "B. 20% 확률로 250만 원 받기",
            "C. 5% 확률로 1,000만 원 받기"
        ]
    }
]

# -------------------------
# 제목
# -------------------------
st.title("RISK & CHOICE")
st.subheader("청소년의 위험 선호도와 금융 의사결정 분석")

st.write(
    "가상의 금전 상황에서 여러 선택지를 비교하고 "
    "자신의 선택 경향을 알아보는 설문입니다."
)

st.info(
    "모든 문항은 가상 상황이며 실제 금전 거래는 없습니다. "
    "각 선택지의 기대값은 동일하게 설정되어 있습니다."
)

# -------------------------
# 설문
# -------------------------
st.divider()
st.header("📝 설문 참여")

with st.form("survey_form"):

    grade = st.selectbox(
        "학년을 선택해 주세요.",
        [
            "선택 안 함",
            "중학교",
            "고등학교 1학년",
            "고등학교 2학년",
            "고등학교 3학년",
            "기타"
        ]
    )

    answers = []

    for i, question in enumerate(questions):

        st.markdown(
            f"### {i + 1}. {question['title']}"
        )

        choice = st.radio(
            "가장 선호하는 선택을 골라 주세요.",
            question["options"],
            key=f"question_{i}",
            index=None
        )

        answers.append(choice)

    consent = st.checkbox(
        "익명 응답을 연구 및 통계 분석에 사용하는 것에 동의합니다."
    )

    submitted = st.form_submit_button(
        "설문 제출하기",
        use_container_width=True
    )

# -------------------------
# 결과 저장 및 개인 결과
# -------------------------
if submitted:

    if not consent:
        st.warning("설문 참여 동의가 필요합니다.")

    elif any(answer is None for answer in answers):
        st.warning("10개 문항에 모두 응답해 주세요.")

    else:
        letters = [
            answer[0] for answer in answers
        ]

        score = sum(
            {"A": 0, "B": 1, "C": 2}[letter]
            for letter in letters
        )

        conn.execute(
            """
            INSERT INTO responses
            (grade, answers, score, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                grade,
                json.dumps(letters),
                score,
                datetime.now().isoformat()
            )
        )

        conn.commit()

        st.session_state["my_score"] = score
        st.session_state["my_answers"] = letters
        st.session_state["submitted"] = True

# -------------------------
# 개인 결과 표시
# -------------------------
if st.session_state.get("submitted", False):

    score = st.session_state["my_score"]
    letters = st.session_state["my_answers"]

    st.divider()
    st.header("🎯 나의 설문 결과")

    st.metric(
        "위험 선택 점수",
        f"{score} / 20"
    )

    if score <= 6:
        st.success("안정 선호 경향")
        st.write(
            "상대적으로 확실한 보상을 선택하는 경향이 나타났습니다."
        )

    elif score <= 13:
        st.info("중간 위험 선호 경향")
        st.write(
            "안정적인 선택과 위험을 감수하는 선택이 함께 나타났습니다."
        )

    else:
        st.warning("위험 감수 선호 경향")
        st.write(
            "상대적으로 높은 보상을 기대하는 선택이 많이 나타났습니다."
        )

    st.caption(
        "이 점수는 설문 내 선택을 단순히 수치화한 결과이며 "
        "검증된 심리검사나 실제 투자 성향 진단이 아닙니다."
    )

    personal_df = pd.DataFrame({
        "문항": [f"{i+1}번" for i in range(10)],
        "선택": letters
    })

    st.subheader("문항별 나의 선택")
    st.dataframe(personal_df, hide_index=True)

# -------------------------
# 전체 통계
# -------------------------
st.divider()
st.header("📊 전체 응답 통계")

df = pd.read_sql_query(
    "SELECT * FROM responses",
    conn
)

if len(df) == 0:

    st.write("아직 등록된 응답이 없습니다.")

else:

    col1, col2 = st.columns(2)

    with col1:
        st.metric("전체 참여자", f"{len(df)}명")

    with col2:
        st.metric(
            "평균 위험 선택 점수",
            f"{df['score'].mean():.2f}점"
        )

    st.metric(
        "중앙값",
        f"{df['score'].median():.1f}점"
    )

    st.subheader("위험 선택 점수 분포")

    st.bar_chart(
        df["score"].value_counts().sort_index()
    )

    # 문항별 선택 비율
    st.subheader("문항별 선택 비율")

    all_answers = [
        json.loads(value)
        for value in df["answers"]
    ]

    for i in range(10):

        choices = [
            row[i] for row in all_answers
        ]

        counts = pd.Series(
            choices
        ).value_counts().reindex(
            ["A", "B", "C"],
            fill_value=0
        )

        percentages = (
            counts / len(df) * 100
        )

        st.write(f"**{i+1}번 문항**")

        chart_df = pd.DataFrame({
            "선택 비율(%)": percentages
        })

        st.bar_chart(chart_df)

    # 학년별 분석
    st.subheader("학년별 평균 점수")

    grade_df = df[
        df["grade"] != "선택 안 함"
    ]

    if len(grade_df) > 0:

        grade_average = (
            grade_df.groupby("grade")["score"]
            .mean()
        )

        st.bar_chart(grade_average)

        st.dataframe(
            grade_average.reset_index()
            .rename(columns={
                "grade": "학년",
                "score": "평균 점수"
            }),
            hide_index=True
        )

    else:
        st.write("학년 정보가 있는 응답이 아직 없습니다.")

st.divider()

st.caption(
    "RISK & CHOICE | 통계 탐구용 설문 웹사이트"
)
