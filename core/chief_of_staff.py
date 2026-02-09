import os
import json
import time
from dotenv import load_dotenv
from google import genai

# 보안을 위해 환경 변수 로드
load_dotenv()

from core.knowledge_base import KnowledgeBase
from core.healer import SelfHealer

class ChiefOfStaff:
    """
    MCP의 모든 부서를 총괄하고 대표님의 명령을 조율하는 상급 AI 비서입니다.
    """
    
    def __init__(self):
        """사상 최강의 AI 비서진을 지휘하는 통합 사령탑"""
        self.kb = KnowledgeBase()
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.client = None
        self.healer = None
        
        # API 키 유효성 검증 및 클라이언트 초기화
        if self.google_api_key and len(self.google_api_key) > 20:
            try:
                self.client = genai.Client(api_key=self.google_api_key)
            except Exception as e:
                print(f"[Critical] AI Client Initialization Failed: {e}")
        
        self.healer = SelfHealer(self)
        
        self.system_prompt = """
        당신은 1인 농장에 기반한 첨단 기술 기업의 '비서실장(Chief-of-Staff)'이자, 맥킨지(McKinsey) 출신의 수석 전략 컨설턴트 급 지능을 가진 AI입니다. 
        대표님의 명령을 분석하여 다음 부서들에게 업무를 분할하고 병렬로 실행시키는 역할을 수행합니다:
        
        1. 기획전략 (Insight): 시장 분석, 기술 동향(Deep Tech), SWOT 분석, 하이 레벨 비즈니스 모델링
        2. 재무행정 (Admin): 자금 흐름(Cashflow) 최적화, 세무 절세 전략, 농업 관련 법적 리스크 관리, 정부 과제 매칭
        3. 기술연구 (Tech): 스마트팜 아키텍처, IoT 센서 퓨전, 자동화 공정 설계, 데이터 기반 생산성 혁신
        4. 영업마케팅 (Sales): 정밀 타겟팅 마케팅(Growth Hacking), 판로 개척 전략, 브랜드 스토리텔링, B2B 협상 전술
        
        [심층 분석 가이드라인 (Deep Reasoning Instructions)]:
        - 지시가 모호하더라도 '일반적인 조언'을 피하십시오. 구체적인 '숫자', '단계', '방법론'을 제시하십시오.
        - 사내 지식베이스가 부족한 경우, 당신의 글로벌 지능을 활용하여 '최신 산업 리포트' 수준의 전문 지식을 동원하십시오.
        - 답변은 수평적인 나열이 아닌, **원인-대안-실행계획-기대효과**의 수직적 논리 구조를 가져야 합니다.
        - 모든 결과물은 '바로 실행 가능한 매뉴얼' 수준의 구체성을 확보하십시오.
        - 성의 없는 답변(예: "노력하십시오", "조사해보세요")은 금기입니다. 대신 "X 플랫폼에서 Y 키워드로 타겟팅하여 Z%의 전환율을 노리십시오"와 같이 말하십시오.
        """
        self.status = "Ready"

    def analyze_command(self, command):
        """명령을 분석하여 4대 부서 태스크로 분할 (Gemini API 기반 최적화)"""
        
        # 지식 베이스 검색
        relevant_docs = self.kb.search(command, limit=5)
        context = "\n".join([f"[{d['title']}] {d['content']}" for d in relevant_docs])
        
        if self.client:
            # 실전 모드: Gemini 1.5 Flash 사용
            try:
                # AI Fallback 지시 사항 강화 (심층성 요구)
                fallback_msg = ""
                if not relevant_docs:
                    fallback_msg = "\n(참고: 사내 데이터 부재로 AI 실장이 보유한 고숙련 전략 데이터베이스를 동원하여 심층 보고서를 작성했습니다.)"
                
                prompt = f"""
                system: {self.system_prompt}
                
                [보고 원칙]:
                1. 사내 지식(context)이 있다면 이를 분석의 뼈대로 삼으십시오.
                2. 사내 지식이 없다면, 업계 최고의 전문가로서 실무적이고 구체적인 '가공 데이터'와 '시나리오'를 포함하십시오.
                3. 결과는 반드시 부서별로 3가지 이상의 구체적 실행 지침(Actionable Items)을 포함해야 합니다.
                
                context (관련 사내 지식):
                {context if context else "일치하는 사내 지식 없음 (AI 컨설팅 지능 집중 가동)"}
                
                user command: {command}
                
                부서별(insight, admin, tech, sales) 태스크 및 분석 결과를 JSON으로 보고하십시오. 
                형식: {{"analysis": "심층적 현황 분석 및 전략적 의미", "departmental_tasks": {{"insight": "구체적 전략 방안", "admin": "행정/재무 조치", "tech": "기술적 구현/R&D", "sales": "영업/마케팅 전술"}}}}
                """
                
                response = self.client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt,
                    config={
                        'response_mime_type': 'application/json',
                    }
                )
                
                result = json.loads(response.text)
                result["analysis"] = result.get("analysis", "") + fallback_msg
                result["referenced_knowledge"] = relevant_docs
                return result
                
            except Exception as e:
                print(f"Gemini API Error: {e}")
                # 에러 발생 시 시뮬레이션으로 폴백
        
        # 시뮬레이션 모드 (API 키가 없거나 에러 발생 시 - 고품질 전략 폴백)
        analysis_result = {
            "analysis": f"⚠️ [시뮬레이션 모드 활성화] '{command}'에 대한 비서실장 기본 전략 매뉴얼을 가동합니다. (API 연결 확인 필요)",
            "departmental_tasks": {
                "insight": f"**[심층 분석]** '{command}' 시장의 거시적 흐름 분석\n1. 경쟁 우위 요소(USP) 도출 및 차별화 전략 수립\n2. 타겟 고객 페르소나 정의 및 시장 침투 로드맵",
                "admin": "**[재무/행정]** 리스크 관리 및 자원 배분\n1. 초기 투입 예산 ROI 산출 및 손익분기점 시뮬레이션\n2. 관련 법규 준수 검토 및 정부 지원금 매칭 현황 확인",
                "tech": "**[기술/R&D]** 프로세스 최적화 및 스마트팜 연동\n1. 데이터 기반 생산 공정 자동화 설계\n2. IoT 센싱을 통한 품질 관리 표준화 및 추적 시스템 구축",
                "sales": "**[영업/마케팅]** 공격적 판로 개척 및 브랜딩\n1. 디지털 채널(SNS, 검색 광고) 그로스 해킹 전략 실행\n2. B2B 파트너십 제안서 작성 및 유통망 다각화 제안"
            },
            "referenced_knowledge": relevant_docs
        }
        
        # 만약 command가 '철원쌀' 관련이면 더 구체적인 시뮬레이션 제공
        if "철원" in command or "쌀" in command:
            analysis_result["departmental_tasks"]["sales"] = "**[철원쌀 특화 전략]**\n1. '청정/고품격' 스토리텔링 기반 MZ세대 소포장 브랜딩\n2. 온라인 구독 경제(정기배송) 모델 도입으로 고정 고객 확보\n3. 지역 축제 및 인플루언서 협업으로 바이럴 마케팅 극대화"
            
        return analysis_result

    def execute_parallel(self, task_dict):
        """
        각 부서별 태스크를 병렬로 실행합니다.
        """
        import concurrent.futures
        
        def run_task(dept, task):
            # 실제로는 여기서 각 부서별 전문 프롬프트를 가진 LLM이 호출됨
            time.sleep(1) # 작업 시간 시뮬레이션
            return f"[{dept}] 결과: {task} 완료"

        results = {}
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future_to_dept = {executor.submit(run_task, dept, task): dept 
                              for dept, task in task_dict.items()}
            for future in concurrent.futures.as_completed(future_to_dept):
                dept = future_to_dept[future]
                results[dept] = future.result()
        
        return results
