import streamlit as st
import re

# ==========================================
# 문항별 자동 채점 로직 함수
# ==========================================

def grade_q1(ans1, ans2, ans3):
    score = 0
    feedback = []
    
    # (1) 쉬운 과제 / 노력이 덜 드는 과제
    if re.search(r'(쉽|쉬운|단순|노력).*과제|취미', ans1):
        score += 2
        feedback.append("✅ (1)번 정답: '쉬운 과제'의 의미가 잘 포함되었습니다.")
    else:
        feedback.append("❌ (1)번 오답: '쉬운 과제'나 '비교적 쉬운 일'이라는 핵심 의미가 누락되었습니다.")

    # (2) 혼자 집중
    if re.search(r'혼자|집중|차분|독립', ans2):
        score += 2
        feedback.append("✅ (2)번 정답: '혼자 집중함'의 의미가 잘 포함되었습니다.")
    else:
        feedback.append("❌ (2)번 오답: '혼자 집중하는 시간'이라는 결론이 필요합니다.")

    # (3) 사회적 억제 (정확한 용어 요구)
    if ans3.replace(" ", "") == "사회적억제":
        score += 2
        feedback.append("✅ (3)번 정답: '사회적 억제' 용어를 정확히 작성했습니다.")
    else:
        feedback.append(f"❌ (3)번 오답: 정확한 용어는 '사회적 억제'입니다. (작성한 답: {ans3})")
        
    return score, feedback

def grade_q2(answer):
    feedback = []
    is_pass = False
    
    # 1. 오개념 방지: 어려운 과제 + 사람들과 함께/효율적/촉진 (특성 혼동)
    if re.search(r'(어려운|복잡한|도전).*과제.*(함께|효율|촉진|좋다)', answer):
        feedback.append("🚨 [오답 - 오개념] 어려운 과제를 사람들과 함께 하는 것이 좋다고 설명했습니다. (개념 혼동)")
        return False, feedback

    # 2. 결론 방향 확인: 어려운 과제는 혼자 집중해야 한다는 핵심 결론 유무
    has_conclusion = re.search(r'(혼자|집중|차분)', answer)
    if not has_conclusion:
        feedback.append("🚨 [오답 - 결론 누락] '어렵고 복잡한 과제는 혼자 집중해야 한다'는 결론이 명확히 드러나지 않았습니다.")
        return False, feedback

    # 3. 설명 방법의 의미 확인 (용어 없이 특성만 드러나도 인정)
    has_contrast = re.search(r'(반면|하지만|달리|비교|대조|반대로|~지만)', answer)
    has_example = re.search(r'(예를 들어|예컨대|~과목은|~의 경우)', answer)
    has_cause = re.search(r'(때문에|므로|따라서|결과적으로|~서)', answer)
    
    used_methods = []
    if has_contrast: used_methods.append("대조(또는 비교)")
    if has_example: used_methods.append("예시")
    if has_cause: used_methods.append("인과")

    if used_methods:
        feedback.append(f"✅ [정답] 사용된 설명 방법의 특성: {', '.join(used_methods)}")
        feedback.append("✅ [정답] 결론 방향(혼자 집중)이 올바르게 서술되었습니다.")
        is_pass = True
    else:
        feedback.append("⚠️ [부분 점수] 설명 방법(대조, 인과, 예시)의 특성을 나타내는 표현(예: ~반면, 예를 들어, ~때문에)이 부족합니다.")
        
    return is_pass, feedback

# ==========================================
# Streamlit 웹앱 UI 구성
# ==========================================

st.set_page_config(page_title="서논술형 자동 채점 시스템", page_icon="📝", layout="wide")

st.title("📝 서논술형 자동 채점 시스템 (1세트)")
st.markdown("학생들이 작성한 답안을 입력하고 **채점하기** 버튼을 누르면 설정된 루브릭에 따라 자동으로 채점됩니다.")

st.divider()

# --- 문항 1 입력란 ---
st.subheader("[서·논술형 1] 빈칸 채우기")
st.markdown("**(1), (2), (3)에 들어갈 알맞은 말을 작성하세요.**")
col1, col2, col3 = st.columns(3)
with col1:
    q1_1 = st.text_input("(1)번 답안", placeholder="예: 비교적 쉬운 과제")
with col2:
    q1_2 = st.text_input("(2)번 답안", placeholder="예: 혼자 집중함")
with col3:
    q1_3 = st.text_input("(3)번 답안", placeholder="예: 사회적 억제")

# --- 문항 2 입력란 ---
st.subheader("[서·논술형 2] 설명하는 글 쓰기")
st.markdown("**'인공 지능이 그린 그림을 바라보는 시각'에 대한 설명문을 <조건>에 맞추어 작성하시오.**")
q2_ans = st.text_area("답안 입력", placeholder="인공 지능이 그린 그림이 늘어나는 요즘, 우리는 이를...", height=150)

st.divider()

# --- 채점 버튼 및 결과 출력 ---
if st.button("💯 채점하기", type="primary"):
    
    st.header("📊 채점 결과")
    
    # 1번 채점 결과
    st.subheader("[문항 1] 결과")
    score_1, fb_1 = grade_q1(q1_1, q1_2, q1_3)
    st.metric(label="문항 1 획득 점수", value=f"{score_1} / 6 점")
    for fb in fb_1:
        st.write(fb)
        
    st.markdown("---")
    
    # 2번 채점 결과
    st.subheader("[문항 2] 결과")
    if q2_ans.strip() == "":
        st.warning("문항 2의 답안이 입력되지 않았습니다.")
    else:
        is_pass, fb_2 = grade_q2(q2_ans)
        if is_pass:
            st.success("최종 결과: 통과 (모범 답안 기준 충족)")
        else:
            st.error("최종 결과: 미통과 (조건 누락 또는 오개념 발생)")
            
        for fb in fb_2:
            st.write(fb)
            
        # 선택지별 모범 답안 제시 (선택지 문항 요구사항 반영)
        with st.expander("💡 선택지별 모범 답안 모두 보기"):
            st.markdown("""
            **[선택 1: 대조, 예시 활용]**
            > 비교적 쉬운 과제를 할 때는 타인과 함께 있는 것이 좋지만(**대조**), 어렵고 복잡한 과제는 혼자 집중해야 한다(**결론**). 예를 들어 평소 친숙한 과목은 친구들과 공부하는 것이 효율적이다(**예시**).
            
            **[선택 2: 인과, 대조 활용]**
            > 도전이 필요한 과제는 충분한 연습이 필요하므로 혼자 차분하게 집중해야 한다(**인과/결론**). 반면, 쉬운 과제는 도서관 등에서 타인과 함께 하는 것이 효율적일 수 있다(**대조**).
            """)