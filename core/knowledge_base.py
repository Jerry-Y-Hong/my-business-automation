import os
import json
import numpy as np
from google import genai
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class KnowledgeBase:
    """
    대표님의 사업 문서, 기술 도면, 마케팅 전략 등 전사적 지식을 관리하며,
    Gemini 임베딩 기반의 지능형 벡터 검색과 유연한 키워드 검색을 지원합니다.
    """
    
    def __init__(self, data_dir="data/vector_db"):
        self.data_dir = data_dir
        self.index_file = os.path.join(data_dir, "index.json")
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        self.knowledge_data = self._load_index()
        
        # Gemini API 설정
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.client = None
        if self.google_api_key and len(self.google_api_key) > 20:
            try:
                self.client = genai.Client(api_key=self.google_api_key)
            except Exception as e:
                print(f"[Warning] Embedding client init failure: {e}")

    def _load_index(self):
        if os.path.exists(self.index_file):
            try:
                with open(self.index_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data if isinstance(data, dict) else {}
            except (json.JSONDecodeError, IOError) as e:
                print(f"[Error] Failed to load index: {e}")
        return {}

    def save_index(self):
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(self.knowledge_data, f, ensure_ascii=False, indent=4)

    def _get_embedding(self, text):
        if not self.client:
            return None
        try:
            # 텍스트가 너무 길면 잘라줌
            safe_text = text[:3000]
            response = self.client.models.embed_content(
                model='models/embedding-001',
                contents=safe_text
            )
            return response.embeddings[0].values
        except Exception as e:
            print(f"Embedding Error: {e}")
            return None

    def add_document(self, title, content, department="General"):
        doc_id = str(len(self.knowledge_data) + 1)
        # 중복 방지 (제목 기준)
        for d in self.knowledge_data.values():
            if d['title'] == title: return None
            
        embedding = self._get_embedding(f"{title} {content}")
        
        self.knowledge_data[doc_id] = {
            "title": title,
            "content": content,
            "department": department,
            "embedding": embedding,
            "added_at": str(datetime.now().isoformat())
        }
        self.save_index()
        return doc_id

    def search(self, query, limit=5, department=None):
        if not self.knowledge_data or not query.strip():
            return []

        query = query.strip()
        q_lower = query.lower()
        
        # 1. 벡터 검색
        vector_results = {}
        query_embedding = self._get_embedding(query)
        
        if query_embedding is not None:
            q_v = np.array(query_embedding)
            for d_id, doc in self.knowledge_data.items():
                if department and doc.get("department") != department: continue
                if "embedding" in doc and doc["embedding"] is not None:
                    d_v = np.array(doc["embedding"])
                    # Cosine Similarity
                    sim = np.dot(q_v, d_v) / (np.linalg.norm(q_v) * np.linalg.norm(d_v) + 1e-9)
                    vector_results[d_id] = (doc, float(sim) * 2.0) # 가중치 상향

        # 2. 키워드 검색 (고도화)
        keyword_results = {}
        # 불용어 처리 및 핵심 단어 추출 (단순 공백 분리보다 개선)
        q_parts = [p.strip() for p in q_lower.split() if len(p.strip()) > 1]
        
        for d_id, doc in self.knowledge_data.items():
            if department and doc.get("department") != department: continue
            
            score = 0
            text = (doc["title"] + " " + doc["content"]).lower()
            
            # 2-1. 전체 구문 포함 시 강력 가중치
            if q_lower in text: score += 3.0
            
            # 2-2. 개별 단어 매칭 가중치 (부분 일치 지원)
            match_count = 0
            for part in q_parts:
                if part in text:
                    score += 1.0
                    match_count += 1
            
            # 2-3. 제목에 포함 시 추가 가중치
            if q_lower in doc["title"].lower(): score += 2.0
            
            if score > 0:
                keyword_results[d_id] = (doc, score)

        # 3. 결과 통합 및 정렬
        combined = {}
        for d_id, (doc, score) in vector_results.items():
            combined[d_id] = (doc, score)
            
        for d_id, (doc, score) in keyword_results.items():
            if d_id in combined:
                # 합산 점수 및 매칭 품질 보정
                combined[d_id] = (doc, combined[d_id][1] + score)
            else:
                combined[d_id] = (doc, score)
        
        sorted_res = sorted(combined.values(), key=lambda x: x[1], reverse=True)
        return [r[0] for r in sorted_res[:limit]]

    def reload(self):
        self.knowledge_data = self._load_index()

    def rebuild_embeddings(self):
        """기존 문서들의 누락된 임베딩을 다시 생성합니다."""
        count = 0
        for d_id, doc in self.knowledge_data.items():
            if doc.get("embedding") is None:
                doc["embedding"] = self._get_embedding(f"{doc['title']} {doc['content']}")
                count += 1
        if count > 0:
            self.save_index()
        return count
