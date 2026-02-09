import streamlit as st
import pandas as pd
import time
import os
from datetime import datetime
from dotenv import load_dotenv
import importlib
from core.persistence import save_session_state, load_session_state, clear_saved_state

# 보안 환경 변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="MCP Central Command",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 0. 전역 설정 ---
ENGINE_KEY = "mcp_engine_v5"

# --- 1. 초기화 및 자기 회복 시스템 ---
def init_session():
    """AI 엔진 및 세션 상태 초기화 (초강력 정합성 보장)"""
    load_dotenv(override=True)
    
    # 저장된 세션 복원 시도
    if "restored" not in st.session_state:
        load_session_state()
        st.session_state["restored"] = True
    
    reboot_needed = False
    if ENGINE_KEY in st.session_state:
        try:
            # 실전 호출 테스트: limit 파라미터가 작동하는지 확인
            st.session_state[ENGINE_KEY].kb.search("test", limit=1)
        except:
            reboot_needed = True
            
    if reboot_needed:
        st.session_state.clear()
        st.cache_data.clear()
        st.rerun()

    if ENGINE_KEY not in st.session_state:
        try:
            # 모듈 강제 리로드 (캐시된 클래스 정의 파기)
            import core.knowledge_base
            import core.chief_of_staff
            importlib.reload(core.knowledge_base)
            importlib.reload(core.chief_of_staff)
            
            from core.chief_of_staff import ChiefOfStaff
            st.session_state[ENGINE_KEY] = ChiefOfStaff()
        except Exception as e:
            st.error(f"❌ 엔진 초기화 중 치명적 오류: {e}")
            if st.button("🚨 시스템 강제 콜드 부트", key="cold_boot_main"):
                st.session_state.clear()
                st.rerun()

# 즉시 실행
init_session()

def safe_render(context_name):
    """에러를 감지하고 AI 자가 치유 엔진을 가동하는 데코레이터"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                st.error(f"⚠️ '{context_name}' 영역에서 오류가 감지되었습니다.")
                diagnosis, resolved = {}, False
                
                if ENGINE_KEY in st.session_state and hasattr(st.session_state[ENGINE_KEY], 'healer'):
                    healer = st.session_state[ENGINE_KEY].healer
                    with st.spinner("AI 엔진이 에러를 분석하고 복구 시나리오를 가동 중입니다..."):
                        diagnosis, resolved = healer.handle_exception(e, context_name)
                    
                    # 진단 결과 표시
                    with st.expander("🛠️ AI 자가 진단 및 복구 보고서", expanded=True):
                        st.write(f"**원인 분석:** {diagnosis.get('reason', '분석 중...')}")
                        st.info(f"**AI 처방:** {diagnosis.get('message', '조치 중...')}")
                        
                    if resolved:
                        if diagnosis.get("action") == "ResetSession":
                            st.warning("⚠️ 치명적 버전 불일치가 감지되어 시스템을 3초 후 자동 리부팅합니다...")
                            time.sleep(3)
                            st.rerun()
                        else:
                            st.success("✅ 시스템이 자동으로 안전 장치를 가동했습니다. 아래 버튼을 눌러 최신 엔진으로 교체해 주세요.")
                            if st.button("🔄 즉시 리부팅 및 최신화", key=f"reboot_{context_name}"): st.rerun()
                    else:
                        st.warning("경고: 자동 복구가 불가능하거나 수동 조치가 필요합니다.")
                        if st.button("♻️ 강제 엔진 초기화", key=f"force_{context_name}"):
                            st.session_state.clear()
                            st.rerun()
                else:
                    st.exception(e)
                    if st.button("♻️ 시스템 강제 리셋 (오류 지속 시)", key=f"reset_{context_name}"):
                        st.session_state.clear()
                        st.rerun()
        return wrapper
    return decorator

def render_styles():
    """프리미엄 테마 CSS 적용 및 커서 상호작용 최적화"""
    st.markdown("""
        <style>
        .main { background-color: #0e1117; }
        .stMetric {
            background-color: #1a1c24;
            padding: 15px;
            border-radius: 10px;
            border: 1px solid #30363d;
        }
        .status-card {
            padding: 20px;
            border-radius: 10px;
            border-left: 5px solid #00d4ff;
            background-color: #1a1c24;
            margin-bottom: 10px;
        }
        h1, h2, h3 { color: #f0f6fc; }
        
        /* 마우스 커서 및 상호작용 피드백 강화 (아이콘 포함) */
        div[data-testid="stSelectbox"] [role="button"], 
        div[data-testid="stSelectbox"] svg,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] { 
            cursor: pointer !important; 
        }
        div[data-testid="stTextInput"] input { cursor: text !important; }
        
        /* 위젯 전체 영역 클릭 감도 및 호버 디자인 */
        div[data-testid="stSelectbox"]:hover, div[data-testid="stTextInput"]:hover {
            border-color: #4e73df;
            box-shadow: 0 0 10px rgba(78, 115, 223, 0.2);
            transition: all 0.3s ease;
        }
        </style>
        """, unsafe_allow_html=True)

@safe_render("사이드바 레이다")
def render_sidebar():
    """사이드바: 부서 상태 및 제어판"""
    with st.sidebar:
        st.title("🏛️ MCP 부서 현황")
        st.markdown("---")
        st.success("🤖 비서실장 (Chief-of-Staff): 가동 중")
        st.info("📊 기획전략 (Insight): 가동 준비 완료")
        st.info("💰 재무행정 (Admin): 가동 준비 완료")
        st.info("🏢 기술연구 (Tech): 가동 준비 완료")
        st.info("🤝 영업마케팅 (Sales): 가동 준비 완료")
        st.markdown("---")
        if st.button("🔄 시스템 전체 재부팅"):
            clear_saved_state() # 재부팅 시 저장된 상태도 초기화
            st.session_state.clear()
            st.rerun()

        # --- 최근 생성 파일 목록 ---
        st.markdown("---")
        st.subheader("📂 최근 생성 파일")
        if os.path.exists("outputs"):
            files = sorted(os.listdir("outputs"), reverse=True)[:5]
            if not files:
                st.caption("생성된 파일이 없습니다.")
            for f in files:
                with st.expander(f"📄 {f}"):
                    try:
                        with open(os.path.join("outputs", f), "r", encoding="utf-8") as file:
                            content = file.read()
                            st.text_area("내용 미리보기", content, height=100, key=f"view_{f}")
                            st.download_button(label="다운로드", data=content, file_name=f, key=f"dl_{f}")
                    except Exception as e:
                        st.error("파일 읽기 오류")

def format_task_content(content):
    """태스크 내용을 마크다운 형식으로 변환"""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        return "\n".join([f"- {item}" for item in content])
    elif isinstance(content, dict):
        return "\n".join([f"### {key}\n{value}" for key, value in content.items()])
    return str(content)

def export_integrated_report(query, tasks):
    """전체 부서의 태스크를 통합하여 CSV(Matrix) 및 MD 파일로 생성"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    import re
    
    # 1. CSV 생성 (Matrix Format: 행=부서, 열=태스크1,2,3...)
    matrix_data = []
    dept_map = {"insight": "📊 기획전략", "admin": "⚖️ 재무행정", "tech": "🔧 기술연구", "sales": "💰 영업마케팅"}
    
    for dept, content in tasks.items():
        extracted_tasks = []
        if isinstance(content, str):
            # 1. , - , * 등으로 시작하는 줄을 태스크로 간주
            for line in content.split('\n'):
                line = line.strip()
                if not line: continue
                # 정규식으로 기호 제거하고 실제 내용만 추출
                cleaned = re.sub(r'^(\d+[\.\)]|[\-\*\+])\s*', '', line)
                if cleaned: extracted_tasks.append(cleaned)
        elif isinstance(content, list):
            extracted_tasks = [str(item) for item in content]
            
        if not extracted_tasks and isinstance(content, str):
             extracted_tasks = [l for l in content.split('\n') if len(l.strip()) > 2][:5]
             
        row = {"부서/분류": dept_map.get(dept, dept)}
        for i, t in enumerate(extracted_tasks[:6]): # 최대 6개 태스크까지
            row[f"태스크 {i+1}"] = t
        matrix_data.append(row)
        
    df = pd.DataFrame(matrix_data)
    csv_path = f"outputs/Report_{timestamp}_Integrated.csv"
    os.makedirs("outputs", exist_ok=True)
    df.to_csv(csv_path, index=False, encoding="utf-8-sig") # 엑셀 호환 인코딩
    
    # 2. 통합 리포트 MD 생성 (워드용)
    md_content = f"# 📑 통합 전략 보고서: {query}\n\n"
    md_content += f"**생성 일시:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    
    dept_map = {"insight": "📊 기획전략", "admin": "⚖️ 재무행정", "tech": "🔧 기술연구", "sales": "💰 영업마케팅"}
    
    for dept, content in tasks.items():
        dept_name = dept_map.get(dept, dept.upper())
        md_content += f"## {dept_name}\n"
        md_content += format_task_content(content) + "\n\n"
        md_content += "---\n\n"
        
    md_path = f"outputs/Report_{timestamp}_Integrated.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    return csv_path, md_path

# --- 2. 통합 대시보드 (Unified Intelligent Interface) ---
@safe_render("통합 대시보드")
def render_dashboard():
    """검색과 명령을 하나로 통합한 지능형 대시보드"""
    
    # 2.0 헤더 및 통합 입력바 (Smart Omnibar)
    st.markdown("""
        <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="color: #f0f6fc; font-size: 3em; margin-bottom: 10px;">🧠 MCP Intelligent Hub</h1>
            <p style="color: #8b949e; font-size: 1.2em;">"무엇을 도와드릴까요? 지식 검색과 비즈니스 전략을 동시에 수행합니다."</p>
        </div>
    """, unsafe_allow_html=True)

    # 통합 입력 세션 처리
    if "query" not in st.session_state: st.session_state["query"] = "" # 초기화
    
    with st.container():
        # 구글 스타일의 중앙 집중형 입력창
        c1, c2, c3 = st.columns([1, 6, 1])
        with c2:
            query_input = st.text_input(
                "Unified Input", 
                placeholder="예: '철원쌀 판매 마케팅 전략' 또는 '농업 법인 설립 절차'...", 
                label_visibility="collapsed",
                key="main_query_input"
            )
            
            # 🚀 실행 버튼 (엔터키 대용)
            if query_input and query_input != st.session_state["query"]:
                st.session_state["query"] = query_input
                st.session_state["executed"] = False # 재실행 트리거

    # --- 3. 로직 실행 및 결과 렌더링 ---
    if st.session_state.get("query"):
        current_query = st.session_state["query"]
        
        # A. 지식 검색 (Source)
        st.write("") # 간격
        st.subheader(f"📚 Knowledge Context: '{current_query}'")
        
        kb = st.session_state[ENGINE_KEY].kb
        
        # 검색 실행 (항상 수행)
        with st.spinner("🔍 사내 지식 라이브러리를 스캔 중..."):
            search_results = kb.search(current_query, limit=4)
        
        # 검색 결과 카드 렌더링 (가로 배치)
        if search_results:
            cols = st.columns(len(search_results) if len(search_results) < 4 else 4)
            for idx, res in enumerate(search_results[:4]):
                with cols[idx]:
                    st.markdown(f"""
                    <div style="background-color: #21262d; padding: 15px; border-radius: 10px; border: 1px solid #30363d; height: 180px; overflow: hidden;">
                        <div style="color: #4e73df; font-weight: bold; margin-bottom: 5px;">[{res['department']}] {res['title'][:15]}...</div>
                        <div style="color: #c9d1d9; font-size: 0.9em;">{res['content'][:80]}...</div>
                    </div>
                    """, unsafe_allow_html=True)
                    with st.expander("더 보기"):
                        st.write(res['content'])
        else:
            st.info("ℹ️ 직접적으로 일치하는 사내 문서는 없지만, AI가 외부 지식과 추론을 통해 전략을 수립합니다.")

        st.divider()

        # B. AI 전략 리포트 (Deep Answer)
        st.subheader("💡 Chief-of-Staff Insight Report")
        
        if not st.session_state.get("executed"):
            with st.spinner("🧠 비서실장이 맥킨지식 전략 프레임워크를 가동하여 분석 중입니다..."):
                # 실제 AI 엔진 호출
                ai_response = st.session_state[ENGINE_KEY].analyze_command(current_query)
                st.session_state["ai_response"] = ai_response
                st.session_state["executed"] = True

        # 분석 결과 표시
        if "ai_response" in st.session_state:
            res = st.session_state["ai_response"]
            
            # 실전 모드 확인
            is_sim = "⚠️ [시뮬레이션 모드 활성화]" in res.get("analysis", "")
            if is_sim:
                st.warning("📡 **알림:** 현재 AI 엔진이 오프라인(시뮬레이션) 모드입니다.")

            # 메인 분석 내용
            st.markdown(f"""
                <div style="background-color: { '#3b2f1a' if is_sim else '#1a1c24' }; padding: 25px; border-radius: 15px; border-left: 8px solid { '#ffa500' if is_sim else '#4e73df' }; line-height: 1.7; font-size: 1.05em; margin-bottom: 20px;">
                    {res.get("analysis", "분석 중...")}
                </div>
            """, unsafe_allow_html=True)

            # 상태 변경 시 자동 저장
            save_session_state()

            # C. Actionable Execution (부서별 실행 탭)
            st.subheader("🚀 Actionable Items & Execution")
            
            t_insight, t_admin, t_tech, t_sales = st.tabs(["📊 기획전략", "⚖️ 재무행정", "🔧 기술연구", "💰 영업마케팅"])
            tasks = res.get("departmental_tasks", {})
            
            with t_insight:
                st.markdown(f"**전략 방안:**\n{tasks.get('insight', '내용 없음')}")
                st.write("")
                if st.button("📑 [승인] 정식 기획서(PDF/MD) 생성", key="act_insight"):
                    # 실제 파일 생성 로직 (Simulated)
                    os.makedirs("outputs", exist_ok=True)
                    content = format_task_content(tasks.get('insight'))
                    full_content = f"# 전략 기획서: {current_query}\n\n{content}"
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(full_content)
                    st.success(f"✅ 기획서 초안이 생성되었습니다: `{file_path}`")
                    with st.expander("📄 파일 내용 미리보기", expanded=True):
                        st.markdown(full_content)

            with t_admin:
                st.markdown(f"**행정 조치:**\n{tasks.get('admin', '내용 없음')}")
                
            with t_tech:
                st.markdown(f"**기술 구현:**\n{tasks.get('tech', '내용 없음')}")

            with t_sales:
                st.markdown(f"**영업 전술:**\n{tasks.get('sales', '내용 없음')}")
                st.write("")
                if st.button("📝 [승인] 마케팅 블로그 초안 생성", key="act_sales"):
                    # 실제 파일 생성 로직 (Simulated)
                    os.makedirs("outputs", exist_ok=True)
                    content = format_task_content(tasks.get('sales'))
                    full_content = f"# [블로그] {current_query} 비법 공개!\n\n{content}"
                    with open(blog_path, "w", encoding="utf-8") as f:
                        f.write(full_content)
                    st.success(f"✅ 블로그 원고가 생성되었습니다: `{blog_path}`")
                    with st.expander("📄 파일 내용 미리보기", expanded=True):
                        st.markdown(full_content)
            
            # 병렬 실행 시뮬레이션
            st.session_state[ENGINE_KEY].execute_parallel(tasks)

            st.divider()
            st.subheader("📥 Data Export (종합 보고서)")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("📊 구글 시트용 데이터 추출 (CSV)", key="export_csv"):
                    csv, _ = export_integrated_report(current_query, tasks)
                    st.success(f"✅ CSV 데이터 추출 완료: `{csv}`")
                    with open(csv, "rb") as f:
                        st.download_button("📥 CSV 다운로드", f, file_name=os.path.basename(csv))
            with c2:
                if st.button("📑 워드 호환 통합 리포트 (MD)", key="export_md"):
                    _, md = export_integrated_report(current_query, tasks)
                    st.success(f"✅ 통합 리포트 생성 완료: `{md}`")
                    with open(md, "r", encoding="utf-8") as f:
                        st.download_button("📥 리포트 다운로드", f, file_name=os.path.basename(md))

@safe_render("시스템 상태")
def render_system_status():
    """시스템 상태 및 실시간 알림 센터"""
    st.subheader("⚙️ System Status")
    cos_client = getattr(st.session_state[ENGINE_KEY], 'client', None)
    st.write(f"**LLM Engine:** {'🟢 Active (Gemini)' if cos_client else '🟠 Simulation Mode'}")
    
    st.divider()
    st.header("🔔 실시간 알림")
    st.markdown("""
        <div class="status-card"><b>[기술연구]</b> 수직농장 센서 정상 작동 중 (22°C, 65%)</div>
        <div class="status-card"><b>[재무행정]</b> 2026년 상반기 정책 자금 공고 확인됨</div>
        <div class="status-card" style="border-left-color: #ff4b4b;"><b>[영업마케팅]</b> 일본 바이어 긴급 문의 수신 (1건)</div>
    """, unsafe_allow_html=True)


# --- 메인 실행 로직 ---
render_styles()
render_sidebar()
render_dashboard() # Unified Interface 호출
st.divider()
render_system_status() # 하단 배치

st.markdown("---")
st.caption("© 2026 MCP Automation System - Unified Intelligence Architecture")
