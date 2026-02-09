import json
import os
import streamlit as st
from datetime import datetime

STATE_FILE = ".session_state.json"

def save_session_state():
    """현재 세션의 핵심 데이터를 로컬 파일에 저장합니다."""
    # 저장할 핵심 키 목록
    keys_to_save = ["query", "ai_response", "executed"]
    
    state_data = {}
    for key in keys_to_save:
        if key in st.session_state:
            state_data[key] = st.session_state[key]
            
    # 타임스탬프 추가
    state_data["_timestamp"] = datetime.now().isoformat()
    
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error saving state: {e}")

def load_session_state():
    """저장된 세션 데이터를 불러와 복원합니다."""
    if not os.path.exists(STATE_FILE):
        return
    
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state_data = json.load(f)
            
        # 데이터 유효성 검사 (너무 오래된 데이터는 무시할 수도 있음 - 여기서는 생략)
        for key, value in state_data.items():
            if key in ["query", "ai_response", "executed"]:
                st.session_state[key] = value
                
    except Exception as e:
        print(f"Error loading state: {e}")

def clear_saved_state():
    """저장된 상태 파일을 삭제합니다."""
    if os.path.exists(STATE_FILE):
        try:
            os.remove(STATE_FILE)
        except Exception as e:
            print(f"Error clearing state: {e}")
