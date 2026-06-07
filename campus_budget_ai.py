import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import calendar as py_calendar
from streamlit_calendar import calendar

st.set_page_config(
    page_title="Campus Budget AI",
    page_icon="💰",
    layout="wide"
)

# -----------------------
# Session State
# -----------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "events" not in st.session_state:
    st.session_state.events = []

if "expenses" not in st.session_state:
    st.session_state.expenses = pd.DataFrame(
        columns=["날짜", "금액", "카테고리"]
    )

# -----------------------
# CSS
# -----------------------

st.markdown("""
<style>

[data-testid="stAppViewContainer"]{
    background:#f5f7fb;
}

.main-title{
    text-align:center;
    font-size:50px;
    font-weight:bold;
    color:#2E86DE;
}

.sub-title{
    text-align:center;
    color:gray;
    margin-bottom:30px;
}

.stButton > button{
    border-radius:12px;
    height:50px;
    width:100%;
}

[data-testid="metric-container"]{
    background:white;
    border-radius:15px;
    padding:15px;
    box-shadow:0px 2px 8px rgba(0,0,0,0.08);
}

.stTabs [data-baseweb="tab"]{
    font-size:18px;
    font-weight:600;
}

</style>
""", unsafe_allow_html=True)

# -----------------------
# Login
# -----------------------

if not st.session_state.logged_in:

    st.markdown(
        '<p class="main-title">💰 Campus Budget AI</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="sub-title">대학생 맞춤 소비관리 플랫폼</p>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1,2,1])

    with center:

        st.subheader("로그인")

        user = st.text_input(
            "아이디",
            placeholder="아이디 입력"
        )

        pw = st.text_input(
            "비밀번호",
            type="password",
            placeholder="비밀번호 입력"
        )

        if st.button("로그인"):

            st.session_state.logged_in = True
            st.rerun()

    st.stop()

# -----------------------
# Main Title
# -----------------------

st.markdown(
    '<p class="main-title">💰 Campus Budget AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-title">AI 기반 대학생 소비관리 플랫폼</p>',
    unsafe_allow_html=True
)

# -----------------------
# Sidebar
# -----------------------

st.sidebar.header("💰 예산 설정")

monthly_budget = st.sidebar.number_input(
    "월 예산",
    min_value=0,
    value=600000,
    step=10000
)

fixed_cost = st.sidebar.number_input(
    "고정비",
    min_value=0,
    value=100000,
    step=1000
)

event_cost_sum = sum(
    event.get("cost", 0)
    for event in st.session_state.events
)

available_budget = max(
    monthly_budget
    - fixed_cost
    - event_cost_sum,
    0
)

today = datetime.today()

days_in_month = py_calendar.monthrange(
    today.year,
    today.month
)[1]

remaining_days = max(
    days_in_month - today.day + 1,
    1
)

daily_budget = (
    available_budget /
    remaining_days
)

# -----------------------
# Tabs
# -----------------------

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "🏠 Home",
        "📅 Planner",
        "💰 Expense",
        "📊 Analyze"
    ]
)
# -----------------------
# Home
# -----------------------

with tab1:

    st.header("💰 이번 달 예산 현황")

    total_spent = 0

    if len(st.session_state.expenses) > 0:
        total_spent = st.session_state.expenses["금액"].sum()

    remaining_budget = max(
        available_budget - total_spent,
        0
    )

    fig = go.Figure(
        go.Pie(
            values=[
                total_spent,
                remaining_budget
            ],
            hole=0.75,
            textinfo="none"
        )
    )

    fig.update_layout(
        height=500,
        showlegend=False,
        annotations=[
            dict(
                text=f"남은 예산<br>{remaining_budget:,.0f}원",
                x=0.5,
                y=0.5,
                showarrow=False,
                font_size=24
            )
        ]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # 카테고리별 권장 예산

    food_budget = available_budget * 0.4
    transport_budget = available_budget * 0.1
    culture_budget = available_budget * 0.2
    etc_budget = available_budget * 0.3

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "🍜 식비",
            f"{food_budget:,.0f}원"
        )

    with c2:
        st.metric(
            "🚌 교통",
            f"{transport_budget:,.0f}원"
        )

    with c3:
        st.metric(
            "🎬 문화",
            f"{culture_budget:,.0f}원"
        )

    with c4:
        st.metric(
            "🛍 기타",
            f"{etc_budget:,.0f}원"
        )

    st.markdown("###")

    st.metric(
        "🎯 오늘 권장 소비액",
        f"{daily_budget:,.0f}원"
    )

    st.info(
        f"남은 {remaining_days}일 동안 하루 평균 {daily_budget:,.0f}원 사용 가능"
    )
# -----------------------
# Planner
# -----------------------

with tab2:

    st.header("📅 일정 기반 소비 플래너")

    st.subheader("월간 일정")
    events = []

    for e in st.session_state.events:

        events.append(
            {
                "title": str(e["title"]),
                "start": e["date"].strftime("%Y-%m-%d")
            }
        )

    calendar_data = calendar(
        events=events,
        options={
            "initialView": "dayGridMonth",
            "locale": "ko",
            "height": 650
        },
        key="planner_calendar"
    )



    col1, col2 = st.columns(2)

    with col1:

        event_title = st.text_input(
            "일정 이름",
            key="event_title"
        )

        event_type = st.selectbox(
            "일정 유형",
            [
                "시험기간",
                "생일",
                "여행",
                "축제",
                "데이트",
                "기타"
            ],
            key="event_type"
        )

    with col2:

        event_date = st.date_input(
            "일정 날짜",
            key="event_date"
        )

        event_cost = st.number_input(
            "예상 지출",
            min_value=0,
            step=1000,
            key="event_cost"
        )

    if st.button("일정 등록"):

        if event_title != "":

            st.session_state.events.append(
                {
                    "title": event_title,
                    "date": event_date,
                    "type": event_type,
                    "cost": event_cost
                }
            )

            st.rerun()
            
        else:

            st.warning("일정 이름을 입력하세요.")

    st.markdown("---")

    st.subheader("📋 등록된 일정")

    if len(st.session_state.events) == 0:

        st.info("등록된 일정이 없습니다.")

    else:

        event_df = pd.DataFrame(
            st.session_state.events
        )

        st.dataframe(
            event_df,
            use_container_width=True
        )

        st.subheader("📈 일정별 예상 지출")

        fig = px.bar(
            event_df,
            x="title",
            y="cost",
            color="type",
            text="cost"
        )

        fig.update_layout(
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.metric(
            "예정 지출 총액",
            f"{event_df['cost'].sum():,.0f}원"
        )

# -----------------------
# Expense
# -----------------------

with tab3:

    st.header("💰 소비 내역 관리")

    col1, col2, col3 = st.columns(3)

    with col1:

        expense_date = st.date_input(
            "소비 날짜",
            key="expense_date"
        )

    with col2:

        amount = st.number_input(
            "금액",
            min_value=0,
            step=1000,
            key="amount"
        )

    with col3:

        category = st.selectbox(
            "카테고리",
            [
                "식비",
                "교통",
                "쇼핑",
                "문화",
                "교육",
                "기타"
            ],
            key="category"
        )

    if st.button("지출 추가"):

        row = pd.DataFrame(
            [[expense_date, amount, category]],
            columns=[
                "날짜",
                "금액",
                "카테고리"
            ]
        )

        st.session_state.expenses = pd.concat(
            [
                st.session_state.expenses,
                row
            ],
            ignore_index=True
        )

        st.success("지출 등록 완료")
        st.rerun()

    st.markdown("---")

    st.subheader("📋 소비 내역")

    st.dataframe(
        st.session_state.expenses,
        use_container_width=True
    )

    total_spent = 0

    if len(st.session_state.expenses) > 0:

        total_spent = (
            st.session_state.expenses["금액"]
            .sum()
        )

    remaining_budget = (
        available_budget -
        total_spent
    )

    usage_rate = 0

    if available_budget > 0:

        usage_rate = min(
            total_spent /
            available_budget,
            1
        )

    st.subheader("📊 실시간 예산 현황")

    st.progress(
        usage_rate
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        st.metric(
            "총 소비액",
            f"{total_spent:,.0f}원"
        )

    with c2:

        st.metric(
            "남은 예산",
            f"{remaining_budget:,.0f}원"
        )

    with c3:

        st.metric(
            "예산 사용률",
            f"{usage_rate*100:.1f}%"
        )
# -----------------------
# Analyze
# -----------------------

with tab4:

    st.header("📊 소비 분석")

    total_spent = 0

    if len(st.session_state.expenses) > 0:

        total_spent = (
            st.session_state.expenses["금액"]
            .sum()
        )

    # 카테고리별 소비 분석

    if len(st.session_state.expenses) > 0:

        st.subheader("🥧 카테고리별 소비 비율")

        category_sum = (
            st.session_state.expenses
            .groupby("카테고리")["금액"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_sum,
            names="카테고리",
            values="금액",
            hole=0.5
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("소비 데이터가 없습니다.")

    st.markdown("---")

    # 월말 예측

    st.subheader("📈 월말 소비 예측")

    avg_daily = (
        total_spent /
        max(today.day, 1)
    )

    predicted_spending = (
        avg_daily *
        days_in_month
    )

    predicted_balance = (
        available_budget -
        predicted_spending
    )

    st.metric(
        "예상 월말 지출",
        f"{predicted_spending:,.0f}원"
    )

    st.metric(
        "예상 월말 잔액",
        f"{predicted_balance:,.0f}원"
    )

    st.markdown("---")

    # AI 소비 코치

    st.subheader("🤖 AI 소비 코치")

    if total_spent == 0:

        st.info(
            "아직 소비 내역이 없습니다."
        )

    else:

        food_spending = 0

        food_df = st.session_state.expenses[
            st.session_state.expenses["카테고리"]
            == "식비"
        ]

        if len(food_df) > 0:

            food_spending = (
                food_df["금액"]
                .sum()
            )

        ratio = (
            food_spending /
            total_spent
        )

        if ratio > 0.45:

            st.warning(
                f"식비 비중이 {ratio*100:.1f}%입니다. "
                "식비를 줄이면 월말 잔액이 늘어날 수 있습니다."
            )

        elif predicted_balance < 0:

            st.error(
                "현재 소비 패턴이면 예산 초과가 예상됩니다."
            )

        else:

            st.success(
                "현재 소비 패턴은 안정적입니다 👍"
            )

    # 가장 많이 소비한 분야

    if len(st.session_state.expenses) > 0:

        st.subheader("🏆 TOP 소비 카테고리")

        top_category = (
            st.session_state.expenses
            .groupby("카테고리")["금액"]
            .sum()
            .idxmax()
        )

        top_amount = (
            st.session_state.expenses
            .groupby("카테고리")["금액"]
            .sum()
            .max()
        )

        st.metric(
            "가장 많이 소비한 분야",
            f"{top_category} ({top_amount:,.0f}원)"
        )
        