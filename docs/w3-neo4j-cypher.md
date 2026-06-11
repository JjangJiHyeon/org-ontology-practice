# 회사 조직 온톨로지 W3 LPG · Cypher 실습 기술 가이드

본 문서는 `ontology/org-2026.ttl` RDF 온톨로지를 Neo4j의 LPG(Label Property Graph) 구조로 매핑하고, Cypher 쿼리 언어를 이용해 8대 CQ(Competency Question)를 해결하는 실습 가이드라인을 제공합니다.

---

## 1. LPG (Label Property Graph) 개요

**LPG (Label Property Graph)**는 그래프 데이터베이스의 대표적인 모델로, 데이터 객체를 **노드(Node)**로, 객체 간의 연관관계를 **관계(Relationship)**로 모델링합니다. 
LPG의 특징은 다음과 같습니다.
- **노드(Nodes)**: 하나 이상의 **레이블(Labels)**을 가질 수 있으며, 특정 카테고리/클래스를 나타냅니다.
- **관계(Relationships)**: 반드시 방향성이 존재하며, 단 하나의 **타입(Type)**을 가집니다.
- **속성(Properties)**: 노드와 관계 모두에 **키-값(Key-Value) 쌍** 형태의 속성을 부여할 수 있습니다.

---

## 2. RDF Triple vs LPG 비교

| 비교 항목 | RDF (Resource Description Framework) | LPG (Label Property Graph) |
| :--- | :--- | :--- |
| **기본 구조** | 주어-서어-목적어 (Subject-Predicate-Object) 삼원조(Triple) | 노드(Node), 관계(Relationship), 속성(Property) |
| **식별자** | 글로벌 고유 식별자(IRI) 필수 | 데이터베이스 내부 ID 및 사용자 정의 로컬 ID |
| **관계 속성** | 원칙적으로 에지 자체에 속성을 부여할 수 없음 (RDF-star 등의 확장 필요) | 관계(Relationship)에 키-값 형태의 속성 부여 가능 |
| **스키마** | RDFS/OWL 기반의 엄격하고 의미론적인 추론 지원 | 스키마-리스(Schema-less)에 가까우며 유연하고 실용적인 질의 중심 |
| **용도** | 시맨틱 웹, 오픈 데이터 통합, 복잡한 의미론적 지식 그래프 | 대용량 그래프 탐색, 경로 분석, 실시간 추천 및 GraphRAG 연동 |

---

## 3. RDF $\rightarrow$ LPG 매핑 명세

### 3.1 노드 및 레이블 매핑

RDF Individual(인스턴스)은 Neo4j 노드로 매핑되며, RDF 클래스 타입은 레이블로 매핑됩니다. 특히 조직 단위의 경우 다중 레이블을 적용하여 구조를 단순화합니다.

- **Person**: `(:Person)`
- **Position**: `(:Position)`
- **OrganizationUnit 계열**: `(:OrganizationUnit)`을 기본 레이블로 적용하고 구체적인 하위 클래스를 다중 레이블로 엮습니다.
  - Company $\rightarrow$ `(:OrganizationUnit:Company)`
  - Headquarters $\rightarrow$ `(:OrganizationUnit:Headquarters)`
  - Division $\rightarrow$ `(:OrganizationUnit:Division)`
  - Center $\rightarrow$ `(:OrganizationUnit:Center)`
  - Lab $\rightarrow$ `(:OrganizationUnit:Lab)`

### 3.2 노드 속성 매핑
- **id**: 개체의 ASCII 고유 ID (RDF URI의 fragment/local name)
- **label**: 개체의 한글 표시명 (`rdfs:label "@ko"` 혹은 `displayName`)
- **reportedHeadcount**: `OrganizationUnit` 계열 노드 중 headcount 데이터가 있으면 정수형 속성으로 포함

### 3.3 관계 및 타입 매핑

RDF Object Property는 Neo4j의 관계 타입으로 매핑됩니다.
- `hasLeader` $\rightarrow$ `[:HAS_LEADER]`
- `leads` $\rightarrow$ `[:LEADS]`
- `hasMember` $\rightarrow$ `[:HAS_MEMBER]`
- `memberOf` $\rightarrow$ `[:MEMBER_OF]`
- `hasSubUnit` $\rightarrow$ `[:HAS_SUB_UNIT]`
- `subUnitOf` $\rightarrow$ `[:SUB_UNIT_OF]`
- `hasPosition` $\rightarrow$ `[:HAS_POSITION]`

> [!IMPORTANT]
> **명시적(Explicit) 관계와 추론된(Inferred) 관계의 구분**
> - W3 LPG 변환기(`export_w3_lpg.py`)는 W1/W2에서 구축된 추론 물질화(Materialized Reasoning) 데이터를 포함하여 Neo4j 적재 파일로 내보냅니다.
> - 이때, LPG의 특성을 살려 **모든 관계에 `inferred` 속성(Boolean)**을 추가합니다.
>   - RDF 원본에 직접 기술된 엣지: `inferred = false`
>   - OWL 규칙(InverseOf, SubPropertyOf, Transitive)에 의해 추론되어 복제/확장된 엣지: `inferred = true`
> - 이를 통해 추론 엣지를 활용한 빠른 단방향 조회와, 순수 명시 계층만을 타고 올라가는 엄격한 경로 분석(depth 계산 등)을 동시에 지원합니다.

---

## 4. Cypher 기본 문법 가이드

Cypher는 Neo4j에서 사용하는 선언형 그래프 쿼리 언어입니다. SQL과 유사하게 유형 패턴을 매칭하는 직관적인 구문을 사용합니다.

- **MATCH**: 그래프에서 탐색하고자 하는 노드와 관계의 패턴을 정의합니다.
  - 예: `MATCH (p:Person)-[:MEMBER_OF]->(o:OrganizationUnit)`
- **WHERE**: MATCH 패턴에 추가적인 필터링 조건을 설정합니다.
  - 예: `WHERE o.reportedHeadcount > 5`
- **RETURN**: 최종적으로 반환할 데이터 컬럼 및 별칭(Alias)을 정의합니다.
  - 예: `RETURN p.id AS person_id, o.label AS organization_label`
- **MERGE**: 노드나 관계의 중복 생성을 막는 "Upsert" 구문입니다. 패턴이 이미 존재하면 MATCH하고, 없으면 새로 생성합니다.
  - 예: `MERGE (p:Person {id: "YooJiHyeon"}) SET p.label = "유지현"`

### 가변 길이 경로 (Variable Length Path) 문법
관계 뒤에 `*`를 붙여 경로의 길이(홉 수)를 가변적으로 질의할 수 있습니다.
- `[:SUB_UNIT_OF*1..]`: 거리가 1 이상인 모든 상위 조직 경로 탐색 (Transitive Closure 탐색과 동등)
- `[:SUB_UNIT_OF*1..2]`: 최소 1홉, 최대 2홉 범위의 상위 조직만 탐색

---

## 5. W3 8대 CQ Cypher 해결책 및 분석

### [CQ1] 유지현은 어느 조직에 속해 있는가?
- **쿼리 파일**: `queries/w3/cq1_member_of.cypher`
- **Cypher**:
  ```cypher
  MATCH (p:Person {id: "YooJiHyeon"})-[:MEMBER_OF]->(o:OrganizationUnit)
  RETURN p.id AS person_id, p.label AS person_label, o.id AS organization_id, o.label AS organization_label;
  ```
- **설명**: Person 노드 중 ID가 "YooJiHyeon"인 노드에서 출발하여 `MEMBER_OF` 관계를 통해 도달 가능한 `OrganizationUnit` 노드를 질의합니다. (결과: AICoE / AI_CoE)

### [CQ2] 온톨로지본부의 책임자는 누구인가?
- **쿼리 파일**: `queries/w3/cq2_ontology_leader.cypher`
- **Cypher**:
  ```cypher
  MATCH (o:OrganizationUnit {id: "OntologyHQ"})-[:HAS_LEADER]->(p:Person)
  RETURN o.id AS organization_id, o.label AS organization_label, p.id AS person_id, p.label AS person_label;
  ```
- **설명**: OntologyHQ 조직에서 `HAS_LEADER` 관계를 타는 Person을 조회합니다. (결과: ChaSangMin / 차상민)

### [CQ3] 차상민은 어떤 조직을 이끄는가?
- **쿼리 파일**: `queries/w3/cq3_leads_by_person.cypher`
- **Cypher**:
  ```cypher
  MATCH (p:Person {id: "ChaSangMin"})-[:LEADS]->(o:OrganizationUnit)
  RETURN p.id AS person_id, p.label AS person_label, o.id AS organization_id, o.label AS organization_label;
  ```
- **설명**: `leads` (역관계) 추론 결과를 바탕으로 차상민이 이끄는 조직을 질의합니다. (결과: OntologyHQ / 온톨로지본부)

### [CQ4] 상무 직급자는 누구인가?
- **쿼리 파일**: `queries/w3/cq4_executive_directors.cypher`
- **Cypher**:
  ```cypher
  MATCH (p:Person)-[:HAS_POSITION]->(pos:Position {id: "ManagingDirector"})
  RETURN p.id AS person_id, p.label AS person_label, pos.id AS position_id, pos.label AS position_label;
  ```
- **설명**: Position ID가 "ManagingDirector"인 직급 노드와 `HAS_POSITION`으로 연결된 Person을 모두 찾습니다. (결과: 상무 5인)

### [CQ5] AI CoE본부 산하에는 어떤 조직이 있는가?
- **쿼리 파일**: `queries/w3/cq5_ai_coe_sub_units.cypher`
- **Cypher**:
  ```cypher
  MATCH (hq:OrganizationUnit {id: "AICoEHQ"})-[:HAS_SUB_UNIT]->(o:OrganizationUnit)
  RETURN o.id AS organization_id, o.label AS organization_label;
  ```
- **설명**: AICoEHQ 본부와 직접 연결된 `HAS_SUB_UNIT` 관계를 질의합니다.

### [CQ6] AX1본부의 구성원은 누구인가?
- **쿼리 파일**: `queries/w3/cq6_ax1_members.cypher`
- **Cypher**:
  ```cypher
  MATCH (hq:OrganizationUnit {id: "AX1HQ"})-[:HAS_MEMBER]->(p:Person)
  RETURN p.id AS person_id, p.label AS person_label;
  ```
- **설명**: AX1HQ의 `HAS_MEMBER` 관계를 조회합니다. 이 관계에는 본부장인 한정훈 상무도 `hasLeader` 하위 속성 추론을 거쳐 구성원(`HAS_MEMBER`)으로 추가 생성되어 있으므로 총 10명이 올바르게 반환됩니다.

### [CQ7] 조직별 표시 인원 수는 몇 명인가?
- **쿼리 파일**: `queries/w3/cq7_reported_headcount.cypher`
- **Cypher**:
  ```cypher
  MATCH (o:OrganizationUnit)
  WHERE o.reportedHeadcount IS NOT NULL
  RETURN o.id AS organization_id, o.label AS organization_label, o.reportedHeadcount AS reportedHeadcount;
  ```
- **설명**: `reportedHeadcount` 속성이 있는 조직들을 필터링해 출력합니다.

### [CQ8] 유지현이 속한 조직의 상위 조직 경로는 무엇인가?
- **쿼리 파일**: `queries/w3/cq8_org_path.cypher`
- **Cypher**:
  ```cypher
  MATCH (p:Person {id: "YooJiHyeon"})-[:MEMBER_OF]->(org:OrganizationUnit)
  MATCH path = (org)-[:SUB_UNIT_OF*1.. {inferred: false}]->(parent:OrganizationUnit)
  RETURN parent.id AS organization_id, parent.label AS organization_label, length(path) AS depth;
  ```
- **설명**: 
  - 유지현의 소속 조직(`AICoE`)을 찾고, 그 조직으로부터 명시적 관계(`inferred: false`)만을 타고 올라가는 가변 길이 `SUB_UNIT_OF` 경로 패턴을 정의합니다.
  - `length(path)`를 이용하여 상위 부서까지의 도달 홉(Hop) 수를 `depth` 컬럼으로 직접 계산합니다.
  - **기대 결과**:
    1. `AICoEHQ` (AI_CoE본부) - `depth = 1`
    2. `PineTree` (파인트리) - `depth = 2`

---

## 6. SPARQL vs Cypher 비교 분석

- **지향점**: SPARQL은 RDF의 그래프 턴(Subject Predicate Object) 패턴의 변수 매칭과 트리플 필터링을 다루는 반면, Cypher는 노드와 에지를 시각적 괄호 기호(`(node)-[:RELATION]->(node)`) 형태로 나타내는 패턴 매칭(ASCII-art 스타일)을 사용하여 직관성이 매우 우수합니다.
- **성능**: SPARQL은 대형 온톨로지 통합 모델에서 복잡한 논리 규칙과 필터 조인에 강점이 있지만, Cypher는 관계 탐색 인덱싱(Index-free Adjacency) 아키텍처를 기반으로 하여 다차원 조인이나 가변 경로 탐색 시 SPARQL보다 훨씬 빠른 연산 효율을 보입니다.
- **가변 경로**: SPARQL 1.1의 프로퍼티 패스(`pins:subUnitOf+`) 역시 유사하게 동작하지만, 매치되는 경로의 중간 노드를 얻거나 경로 길이(`length()`)를 동적으로 계산하는 로직은 Cypher가 한층 유연하고 손쉽게 작성할 수 있습니다.

---

## 7. W4 GraphRAG 연동 로드맵 예고

W3에서 구축한 Neo4j LPG 지식 그래프는 **W4 GraphRAG 실습**의 든든한 주춧돌이 됩니다.
- **Text-to-Cypher**: LLM이 자연어로 들어온 사용자 질문(예: "유지현의 상무님은 누구야?")을 Neo4j Cypher 문법으로 자동 변환해 질의하는 텍스트-투-사이퍼 변환 파이프라인으로 확장됩니다.
- **하이브리드 RAG**: 벡터 데이터베이스의 문서 단락 임베딩 조회 결과와 Neo4j의 의미론적 조직 경로 및 관계 팩트 데이터(Structured Knowledge)를 융합하여, 정보 왜곡(환각 현상) 없는 정확한 기업 조직 컨텍스트 답변 생성을 가능케 할 것입니다.
