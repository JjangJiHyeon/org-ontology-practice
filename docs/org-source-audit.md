# 원본 조직도 이미지 대비 정합성 자동 검증 가이드 (W3.5)

본 문서는 원본 조직도 이미지 정보를 바탕으로 온톨로지(RDF/TTL) 및 LPG 산출물(data/*.json, neo4j/*.cypher)의 정합성을 보증하기 위해 도입된 **정합성 자동 검증 하네스(Audit Harness)**의 배경, 흐름, 검증 항목 및 작동 방식을 설명합니다.

---

## 1. 개요 및 배경

### 1.1 왜 이미지 원본을 OCR로 직접 검증하지 않는가?
조직도 이미지를 OCR(광학 문자 인식) 엔진을 통해 매 빌드 시 직접 파싱하여 텍스트를 추출하고 비교하는 방식은 다음과 같은 문제점을 안고 있습니다.
- **오인식 및 왜곡 위험**: 한글 고유 인명(예: `엄기연` $\rightarrow$ `임기연`, `차상민` $\rightarrow$ `차상인`)이나 부서 명칭(예: `온톨로지본부` $\rightarrow$ `온톨로지본 부`)의 띄어쓰기 오인식이 매우 잦습니다.
- **포맷 민감도**: 조직도의 레이아웃, 선 연결 상태, 해상도에 따라 관계성(부서 계층, 부서장 지정선 등)을 OCR 엔진이 부정확하게 유추하여 관계 엣지를 누락하거나 오탐할 확률이 높습니다.
- **비결정적 검증**: 이미지 분석 알고리즘의 비결정적 특성으로 인해 소스 코드나 데이터는 정상임에도 검증 단계에서 FAIL을 출력하는 오경보(False Alarm)가 빈번히 발생하여 자동 빌드 파이프라인의 안전성을 해칩니다.

### 1.2 Source of Truth 방식이 왜 더 안전한가?
이미지를 직접 분석하는 대신, **조직도 이미지로부터 사람이 눈으로 직접 확인하고 확정한 최종 정답 데이터**를 기계가 읽기 쉬운 정형 데이터(`harness/org-source-of-truth.json`)로 최초 1회 수동 정의합니다.
- **신뢰성 보장**: 사람이 직접 판독하여 구축한 골드 스탠다드(Gold Standard)이므로 정답 데이터 자체에 오탈자나 관계성 왜곡이 없습니다.
- **자동화된 전수 검사**: 이 정답표를 기준으로 온톨로지 파일의 트리플 규칙, LPG 데이터 구조, 산출물 내 잔여 오타 문자열 부존재 여부를 기계가 밀리초 단위로 전수 자동 감사하므로 결정적이고 확실한 정합성 보증이 가능합니다.

---

## 2. 정합성 검증 흐름 (Audit Flow)

```mermaid
graph TD
    Image["조직개편 원본 이미지"] -->|사람이 직접 판독 및 수동 타이핑| SOT["harness/org-source-of-truth.json (정답표)"]
    SOT --> Audit["scripts/audit_org_against_source.py (감사 스크립트)"]
    
    TTL["ontology/org-2026.ttl (온톨로지 원본)"] -->|rdflib 로드 및 추론 적용| Audit
    LPG["data/w3-nodes.json / relationships.json (LPG 산출물)"] -->|JSON 로드| Audit
    Cypher["neo4j/w3_seed.cypher (시드 쿼리)"] -->|문자열 전수 스캔| Audit
    
    Audit -->|검증 성공| PASS["ORG SOURCE AUDIT PASSED (exit code 0)"]
    Audit -->|검증 실패| FAIL["ORG SOURCE AUDIT FAILED (exit code 1)"]
```

---

## 3. 검증 항목 목록

`scripts/audit_org_against_source.py` 감사 스크립트가 전수 감사하는 구체적인 검증 항목은 다음과 같습니다.

### 3.1 조직(Organization Unit) 부문
- **TTL 실존 여부**: 정답표의 모든 조직 ID(예: `PineTree`, `AICoEHQ`)가 온톨로지 인스턴스에 존재하는지 확인.
- **레이블 정밀 대조**: TTL 내 `rdfs:label` 혹은 `displayName`이 정답 레이블(예: `"경영지원본부"`)과 빈칸/오타 없이 일치하는지 검사.
- **공식 보고 인원수 검증**: `reportedHeadcount` 데이터 속성 값이 정답표의 인원 통계와 100% 매칭되는지 확인.
- **상위 부서 연결 (`subUnitOf`) 검증**: 각 조직의 상속 구조 계층 경로가 온톨로지 추론 그래프에 정상 반영되었는지 체크.
- **부서장 지정 (`hasLeader` / `leads`) 검증**: 부서와 부서장의 역관계 엣지 정합성 확인.
- **LPG JSON 매핑 검증**: `data/w3-nodes.json`에 해당 조직 노드가 존재하고 `OrganizationUnit` 및 세부 세부타입(Company, Headquarters, Center, Lab 등) 레이블과 속성이 일치하는지 전수 대조.

### 3.2 인물(Person) 부문
- **TTL 실존 여부**: 정답표의 모든 인물 ID(41명)가 온톨로지 인스턴스에 존재하는지 확인.
- **이름 레이블 대조**: 한글 실명 정보 일치 여부 확인.
- **소속 부서 (`memberOf`) 검증**: 인물별 소속 본부/센터/연구소의 관계선 정합성 체크.
- **직급 정보 (`hasPosition`) 검증**: 인물이 올바른 `Position`(CEO, ManagingDirector 등) 개체와 엣지로 이어졌는지 확인.
- **부서장 임무 (`leads`) 검증**: 본부장 등 리더 역할을 맡은 인물만 특정 부서를 이끄는 엣지를 갖는지 확인.
- **LPG JSON 노드 일치**: `w3-nodes.json`에 노드가 존재하고 `Person` 레이블과 속성이 일치하는지 확인.

### 3.3 LPG 관계(Relationship) 부문
- `data/w3-relationships.json` 파일의 모든 `from - type - to` 엣지 리스트를 파싱하여, 정답표에 기반한 직급 연결(`HAS_POSITION`), 소속(`MEMBER_OF`), 부서 이끎(`LEADS`), 상위부서 관계(`SUB_UNIT_OF`), 부서장 관계(`HAS_LEADER`)가 하나도 누락되지 않고 정확한 방향성으로 적재되었는지 전수 확인.

### 3.4 OCR 오인식 오타 및 정규화 문자열 전수 스캔 (중요)
- **대상 파일**:
  - `ontology/org-2026.ttl`
  - `ontology/org-2026.owl`
  - `data/*.json` (`org-2026-members.json`, `w3-nodes.json`, `w3-relationships.json`)
  - `neo4j/w3_seed.cypher`
  - `harness/*expected-results*.json`
- **오타 부재 검증 (`required_absent_labels`)**:
  - 위 대상 파일 내용 텍스트 전수 스캔을 거쳐, OCR이 잘못 인식할 수 있는 위험 오타 문자열(예: `"이재 상"`, `"온톨로지본 부"`, `" 파인트리"`, `"차상인"`)이 **단 하나라도 존재하면 빌드 실패(FAIL)** 처리합니다.
- **올바른 레이블 존재 검증 (`required_correct_labels`)**:
  - 정상 정규화된 한글 레이블들이 산출물 맥락에 유효하게 존재하고 기능하는지 스캔하여 보장합니다.

---

## 4. 실행 방법

프로젝트 루트 디렉토리에서 아래 명령어를 실행하여 검증을 가동합니다.

```powershell
python scripts/audit_org_against_source.py
```

- **출력 결과**:
  - 각 노드 및 관계의 검증이 진행되면서 `[PASS]` 혹은 `[FAIL]` 로그가 터미널에 실시간 리포팅됩니다.
  - 전수 정합성이 성공하면 **`ORG SOURCE AUDIT PASSED`**가 표시되며 성공 리턴(exit code 0)을 보냅니다.
  - 하나라도 위배될 시 상세 에러와 함께 **`ORG SOURCE AUDIT FAILED`**가 발생하고 종료(exit code 1)됩니다.
