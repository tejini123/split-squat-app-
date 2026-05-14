"""Split squat 변형 추천 로직 (placeholder).
논문 결과 확정되면 한 줄씩 업데이트.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Recommendation:
    variant: str          # "IPS", "CON", "both"
    sets: int
    reps: str             # 예: "8-10" 또는 "30s"
    load: str             # 예: "14~28 kg 덤벨 (체중의 20-40%)"
    target_rpe: str       # 예: "7-8" (Borg CR-10 기준, 1=매우 쉬움 ~ 10=최대)
    cautions: list[str]
    rationale: str        # 한 줄 근거


def _kg_from_pct(weight_kg: float, pct_low: float, pct_high: float, hint: str = "덤벨") -> str:
    """체중 % → 실제 kg 범위 변환 (2.5kg 단위 반올림, 덤벨/플레이트 증분)."""
    low = round((weight_kg * pct_low) / 2.5) * 2.5
    high = round((weight_kg * pct_high) / 2.5) * 2.5
    pct_label = f"체중의 {int(pct_low*100)}-{int(pct_high*100)}%"
    return f"{low:g}~{high:g} kg {hint} ({pct_label})"


def recommend(
    *,
    sex: str,
    age: int,
    weight_kg: float,
    height_cm: float,
    goal: str,            # "강화" | "재활" | "퍼포먼스" | "예방"
    pain_site: str,       # "없음" | "무릎" | "허리" | "발목" | "고관절"
    experience: str,      # "초보" | "중급" | "상급"
    balance_sec: float | None = None,
    trapbar_1rm_kg: float | None = None,
) -> Recommendation:
    """입력 기반으로 IPS/CON 변형 추천. 현재는 임상 가이드라인 기반 placeholder."""

    cautions: list[str] = []

    # --- 통증 분기 ---
    if pain_site == "무릎":
        cautions.append("무릎 통증 시 가동범위 축소(반쯤 내려가기), 통증 0-3/10 이내 유지")
    if pain_site == "허리":
        cautions.append("허리 통증 시 체간 회전 부하 큰 CON은 피하고 IPS 우선")
    if pain_site == "발목":
        cautions.append("발목 통증 시 앞발 가동범위 제한, 뒤꿈치 들리지 않게")

    # --- 목적별 베이스 ---
    if goal == "재활":
        sets, reps = 2, "10-12"
        load = "맨몸 또는 2~5 kg 덤벨"
        target_rpe = "4-5"
        # 논문: IPS가 앞다리 RF·Peak GRFz 활성↑ → 앞다리 근력 회복에 유리
        # 단, 허리 통증은 CON의 체간 회전 부하 부담 → IPS 우선
        rationale = "재활: 저부하 + 앞다리 활성 우선 (논문 결과 IPS가 Peak GRFz·RF 활성 ↑)"
        variant = "IPS"
    elif goal == "강화":
        sets, reps = 3, "8-10"
        load = _kg_from_pct(weight_kg, 0.20, 0.40)
        target_rpe = "7-8"
        # 논문: IPS는 앞다리 강조, CON은 반대측 둔근·체간 강조 — 보완적 자극
        rationale = "근비대/근력: IPS(앞다리·RF↑) + CON(반대측 GM·GMed↑) 보완 자극"
        variant = "both"
    elif goal == "퍼포먼스":
        sets, reps = 4, "5-6"
        load = _kg_from_pct(weight_kg, 0.40, 0.60)
        target_rpe = "8-9"
        # 논문: IPS Peak GRFz↑ (출력), CON 체간 안정성↑ — 종목 특성 따라 선택
        rationale = "퍼포먼스: IPS는 앞발 출력(Peak GRFz)↑, CON은 체간 안정성↑ — 종목 특성 따라"
        variant = "both" if experience == "초보" else "CON"
    else:  # 예방
        sets, reps = 3, "10-12"
        load = "맨몸 또는 5~10 kg 덤벨"
        target_rpe = "5-6"
        # 논문: 좌우 비대칭 보정 + 체간 안정성 강화 모두 필요 → 둘 다
        rationale = "부상예방: 좌우 비대칭 보정(IPS) + 체간 안정성(CON) 둘 다"
        variant = "both"

    # --- 트랩바 1RM 기반 부하 보정 (입력 있을 때만) ---
    if trapbar_1rm_kg and trapbar_1rm_kg > 0 and goal in ("강화", "퍼포먼스"):
        # 트랩바 데드리프트 1RM의 일정 비율을 split squat 한쪽 덤벨 부하로 추정
        # 강화: 트랩바 1RM의 10-15% (한쪽 덤벨), 퍼포먼스: 15-25%
        if goal == "강화":
            pct_low, pct_high = 0.10, 0.15
        else:
            pct_low, pct_high = 0.15, 0.25
        low = round((trapbar_1rm_kg * pct_low) / 2.5) * 2.5
        high = round((trapbar_1rm_kg * pct_high) / 2.5) * 2.5
        load = (
            f"{low:g}~{high:g} kg 덤벨 "
            f"(트랩바 1RM의 {int(pct_low*100)}-{int(pct_high*100)}%)"
        )

    # --- 경험 보정 ---
    if experience == "초보":
        cautions.append("초보자: 무게 없이 자세 먼저, 거울 보며 무릎 정렬 체크")
        if variant == "CON":
            variant = "IPS"  # 초보는 안정성 부담 큰 CON 피함
    elif experience == "상급" and goal == "강화":
        sets += 1  # 상급자 볼륨 +1

    # --- 균형 능력 보정 ---
    if balance_sec is not None and balance_sec < 15:
        cautions.append("한발 균형 < 15초: CON 전 안정성 훈련 우선 권장")
        if variant == "CON":
            variant = "both"

    return Recommendation(
        variant=variant,
        sets=sets,
        reps=reps,
        load=load,
        target_rpe=target_rpe,
        cautions=cautions or ["특이사항 없음 — 일반 가이드라인 따름"],
        rationale=rationale,
    )
