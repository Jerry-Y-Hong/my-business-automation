import os
import sys
from datetime import datetime

# 프로젝트 루트를 경로에 추가
sys.path.append(os.getcwd())

from core.knowledge_base import KnowledgeBase

def populate_diverse_knowledge():
    kb = KnowledgeBase()
    
    # 기존 데이터 초기화 (고도화된 버전을 위해)
    kb.knowledge_data = {}
    
    docs = [
        # [Admin/Legal]
        {
            "title": "농업회사법인 설립 및 세제 혜택 안내",
            "content": "농업법인 설립 시 법인세 5년간 50% 감면, 농지 취득세 50% 감면 혜택이 있습니다. 단, 농업인 비중 요건을 준수해야 합니다.",
            "department": "Admin"
        },
        {
            "title": "지식재산권(특허/상표) 보호 전략",
            "content": "독자적인 재배 레시피나 하드웨어 설계는 특허 출원이 필수이며, 글로벌 진출 시 해당 국가의 상표권(Trademark)을 선점해야 보호받을 수 있습니다.",
            "department": "Admin"
        },
        
        # [General Tech]
        {
            "title": "스마트팜 IoT 통신 규격 (MQTT/LoRa)",
            "content": "대규모 농지에서는 저전력 장거리인 LoRa 방식을, 실내 수직농장에서는 실시간성이 높은 MQTT 프로토콜을 사용하는 것이 데이터 수집에 유리합니다.",
            "department": "Tech"
        },
        {
            "title": "수경재배(Hydroponics) 영양액 관리 기초",
            "content": "영양액의 전기전도도(EC)와 산도(pH)는 식물 흡수율에 직결됩니다. 대부분의 채소류는 pH 5.5~6.5 범위를 권장합니다.",
            "department": "Tech"
        },
        {
            "title": "AI 기반 작물 생육 진단 및 데이터 분석",
            "content": "이미지 센싱을 통해 잎의 색상을 분석하여 영양 부족 상태를 판별하며, 회귀 분석 모델을 통해 수확 시기를 예측할 수 있습니다.",
            "department": "Tech"
        },
        
        # [Global/Market]
        # [NEW: User Specific Discovery]
        {
            "title": "철원쌀 프리미엄 판매 및 브랜딩 전략",
            "content": "철원 오대쌀의 브랜드 가치를 극대화하기 위해 '생태학적 청정성'을 데이터로 증명하십시오. B2B 식자재 시장보다는 온라인 직거래와 구독 경제 모델(정기 배송)이 수익성이 높습니다. MZ세대를 타겟으로 한 소포장 및 캐릭터 콜라보레이션 마케팅을 제안합니다.",
            "department": "Sales"
        },
        {
            "title": "지역 특산물(철원쌀) 디지털 마케팅 로드맵",
            "content": "숏폼 영상(Tiktok, Shorts)을 통해 철원 평야의 사계절을 보여주고, '밥맛'의 차이를 시각화하십시오. 스마트스토어 리뷰 데이터를 분석하여 고객 페인포인트를 해결하는 상세페이지 개편이 필요합니다.",
            "department": "Sales"
        }
    ]
    
    print("지식베이스 데이터 주입 및 임베딩 생성 시작...")
    for doc in docs:
        doc_id = kb.add_document(doc["title"], doc["content"], doc["department"])
        print(f"추가됨: ID {doc_id} - {doc['title']}")
    
    print("완료! 총 {}건의 지식이 등록되었습니다.".format(len(kb.knowledge_data)))
    
    print("인덱스 무결성 검사 및 누락된 임베딩 재생성 중...")
    rebuilt_count = kb.rebuild_embeddings()
    print(f"성공: {rebuilt_count}건의 벡터 데이터가 신규 생성되었습니다.")

if __name__ == "__main__":
    populate_diverse_knowledge()
