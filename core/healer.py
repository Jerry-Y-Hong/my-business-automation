import streamlit as st
import traceback
import json
import os
from google import genai

class SelfHealer:
    """
    MCP 시스템의 에러를 감지하고 AI를 통해 자동으로 진단 및 복구하는 지능형 엔진입니다.
    """
    
    def __init__(self, chief_of_staff):
        self.cos = chief_of_staff
        self.client = chief_of_staff.client
        self.error_history = []

    def handle_exception(self, error, context_name="Unknown"):
        """에러 발생 시 호출되는 메인 핸들러"""
        error_msg = str(error)
        tb = traceback.format_exc()
        
        # 1. 에러 로깅
        self.error_history.append({
            "time": st.session_state.get('last_activity', "Just now"),
            "context": context_name,
            "error": error_msg,
            "traceback": tb
        })
        
        # 2. 특정 에러 패턴 선제적 감지 (AI 진단 전 처리)
        # top_k -> limit 전환기의 파편화 오류 처리
        if isinstance(error, TypeError) and ("top_k" in error_msg or "limit" in error_msg):
            diagnosis = {
                "reason": "시스템 업데이트로 인한 검색 파라미터 버전 불일치",
                "action": "ResetSession",
                "message": "검색 기능의 전면 업그레이드로 인해 구형 세션과의 충돌이 감지되었습니다. 즉시 리셋을 실행합니다."
            }
        elif isinstance(error, TypeError) and "unexpected keyword argument" in error_msg:
            diagnosis = {
                "reason": "시스템 업데이트로 인한 버전 불일치 (Signature Mismatch)",
                "action": "ResetSession",
                "message": "새로운 기능이 추가되면서 기존 세션과 충돌이 발생했습니다. 세션을 최신 상태로 갱신합니다."
            }
        else:
            # AI 진단 시도
            diagnosis = self._diagnose_error(error_msg, tb, context_name)
        
        # 3. 자동 복구 시나리오 실행 (세션 클리어 등)
        resolved = self._attempt_recovery(diagnosis)
        
        return diagnosis, resolved

    def _diagnose_error(self, error_msg, tb, context):
        """Gemini AI를 사용하여 에러 원인 및 해결책 분석"""
        # ... (생략된 경우를 대비해 기존 로직 유지)
        if not self.client:
            return {
                "reason": "AI 클라이언트 미연결 (API Key 필요)",
                "action": "Manual",
                "message": "API 키가 설정되지 않아 자가 진단을 수행할 수 없습니다."
            }
            
        try:
            prompt = f"""
            system: 당신은 '자기 회복형(Self-healing)' 시스템의 수석 엔지니어입니다. 
            현재 MCP 시스템에서 발생한 에러를 분석하여 원인과 '자동 복구 방법'을 제시하십시오.
            
            특히 'top_k' 관련 오류는 최근 'limit'으로 파라미터가 명칭 변경되었으므로,
            이와 관련된 오류라면 반드시 'ResetSession' 액션을 지시하십시오.
            
            error_context: {context}
            error_message: {error_msg}
            traceback:
            {tb}
            
            응답 포맷 (JSON):
            {{
                "reason": "원인 요약 (한국어)",
                "action": "ResetSession, ReconnectAPI, ClearCache, ReloadData, Manual 중 선택",
                "message": "대표님께 보고할 내용 (한국어)"
            }}
            """
            
            response = self.client.models.generate_content(
                model='gemini-1.5-flash',
                contents=prompt,
                config={'response_mime_type': 'application/json'}
            )
            
            return json.loads(response.text)
        except Exception as e:
            return {"reason": f"AI 진단 실패: {e}", "action": "Manual", "message": "에러 분석 중 추가 오류가 발생했습니다."}

    def _attempt_recovery(self, diagnosis):
        """진단 결과에 따른 자동 복구 로직 실행"""
        action = diagnosis.get("action")
        ENGINE_KEY = "mcp_engine_v5" # 전역 키와 동기화
        
        try:
            if action == "ResetSession":
                # 전체 세션 초기화
                st.session_state.clear()
                st.cache_data.clear()
                return True
            
            elif action == "ReinitEngine":
                if ENGINE_KEY in st.session_state:
                    del st.session_state[ENGINE_KEY]
                return True
            
            elif action == "ReconnectAPI":
                if hasattr(self.cos, 'init_client'):
                    self.cos.init_client()
                return True
                
            elif action == "ReloadData":
                if hasattr(self.cos, 'kb'):
                    self.cos.kb.reload()
                return True
                
            elif action == "ClearCache":
                st.cache_data.clear()
                return True
                
        except:
            pass
            
        return False
