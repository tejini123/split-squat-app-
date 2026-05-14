"""Split Squat 처방 웹앱 — 트레이너/임상 전문가용."""
import json
from pathlib import Path

import streamlit as st

from rules import recommend


st.set_page_config(page_title="Split Squat 처방", page_icon="🏋️", layout="centered")

DATA_DIR = Path(__file__).parent / "data"
with open(DATA_DIR / "exercises.json", encoding="utf-8") as f:
    EXERCISES = json.load(f)


st.title("Split Squat 처방 도구")
st.caption("트레이너/임상 전문가용 · IPS vs CON 변형 추천")

with st.form("client_form"):
    st.subheader("1. 대상자 정보")
    col1, col2 = st.columns(2)
    with col1:
        sex = st.selectbox("성별", ["남", "여"])
        age = st.number_input("연령", min_value=10, max_value=90, value=25, step=1)
        weight_kg = st.number_input("체중 (kg)", min_value=30.0, max_value=200.0, value=70.0, step=0.5)
    with col2:
        height_cm = st.number_input("신장 (cm)", min_value=130.0, max_value=220.0, value=170.0, step=0.5)
        experience = st.selectbox("운동 경험", ["초보", "중급", "상급"])
        pain_site = st.selectbox("통증 부위", ["없음", "무릎", "허리", "발목", "고관절"])

    st.subheader("2. 목적")
    goal = st.radio(
        "주 목적",
        ["강화", "재활", "퍼포먼스", "예방"],
        horizontal=True,
    )

    st.subheader("3. (선택) 추가 측정")
    col3, col4 = st.columns(2)
    with col3:
        balance_sec = st.number_input(
            "한발 균형 유지 시간 (초, 모르면 0)",
            min_value=0.0, max_value=120.0, value=0.0, step=1.0,
        )
    with col4:
        trapbar_1rm_kg = st.number_input(
            "트랩바 데드리프트 1RM (kg, 모르면 0)",
            min_value=0.0, max_value=400.0, value=0.0, step=2.5,
            help="대상자의 전반적 하체 근력 지표. 모르면 0 입력 — 체중 기반으로만 추천됨.",
        )

    submitted = st.form_submit_button("처방 생성", type="primary", use_container_width=True)


if submitted:
    rec = recommend(
        sex=sex,
        age=age,
        weight_kg=weight_kg,
        height_cm=height_cm,
        goal=goal,
        pain_site=pain_site,
        experience=experience,
        balance_sec=balance_sec if balance_sec > 0 else None,
        trapbar_1rm_kg=trapbar_1rm_kg if trapbar_1rm_kg > 0 else None,
    )

    st.divider()
    st.subheader("📋 처방 결과")
    st.caption(
        "**두 RPE 지표 구분** · "
        "**목표 RPE** = 처방 강도(Borg CR-10, 일반 운동 강도) · "
        "**예상 앞발 누름 감각** = 본 연구 측정값(앞발 지면 누름 감각 RPE 0-10, "
        "일반 강도와 다른 task-specific 지표)"
    )

    variants_to_show = ["IPS", "CON"] if rec.variant == "both" else [rec.variant]
    for v in variants_to_show:
        ex = EXERCISES[v]
        with st.container(border=True):
            st.markdown(f"### {ex['name']}")
            st.markdown(f"_{ex['description']}_")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("세트", rec.sets)
            c2.metric("반복", rec.reps)
            c3.metric(
                "목표 RPE",
                rec.target_rpe,
                help="일반 운동 강도 (Borg CR-10): 1=매우 쉬움 ~ 10=최대",
            )
            c4.metric(
                "예상 앞발 누름 감각",
                ex["push_rpe_expected"],
                help=(
                    f"본 연구(IPS vs CON BSS) 측정값 — 앞발 지면 누름 감각 RPE (0-10). "
                    f"{ex['push_rpe_meta']}. ※ 일반 운동 강도와 다른 task-specific 지표"
                ),
            )
            st.markdown(f"**부하:** {rec.load}")
            st.markdown("**주요 자극 부위:** " + ", ".join(ex["primary_targets"]))
            st.markdown(f"**안정성 요구도:** {ex['stability_demand']}")
            with st.expander("운동 시 체크포인트"):
                for note in ex["notes"]:
                    st.markdown(f"- {note}")
            with st.expander("논문 결과 (IPS vs CON 비교)"):
                for f in ex["thesis_findings"]:
                    st.markdown(f"- {f}")

    st.divider()
    st.markdown("**⚠️ 주의사항**")
    for c in rec.cautions:
        st.markdown(f"- {c}")

    st.info(f"**근거:** {rec.rationale}")

    st.caption(
        "※ 본 도구는 일반 가이드라인 기반 placeholder입니다. "
        "석사논문(IPS vs CON 비교) 결과 확정 시 추천 로직이 업데이트됩니다."
    )
