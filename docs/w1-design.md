# 2026 회사 조직 온톨로지 W1 설계서 (PineTree Ontology)

본 설계서는 2026 조직개편 이미지 정보를 기반으로 구축한 회사 조직 온톨로지의 개념 모델링과 설계 방향을 다룹니다. W1 단계로서 클래스, 속성, 인스턴스, 그리고 기본 추론 규칙을 중심으로 구성하였으며, 향후 W2~W5 단계로 확장할 수 있도록 유연하게 설계했습니다.

---

## 1. 네임스페이스 및 식별자 규칙

- **기본 네임스페이스**: `http://example.org/pins#` (PineTree Ontology)
- **식별자(URI/IRI) 규칙**: 
  - 다국어(한글) 지원 및 시스템 간 이식성을 위해, IRI에는 영문/ASCII 기반의 고유 식별자(예: `:ChaSangMin`, `:OntologyHQ`)를 사용합니다.
  - 한글 실명 및 이름은 `rdfs:label` 속성값에 언어 태그(`@ko`)를 부여하여 관리합니다.
    - 예시: `:ChaSangMin rdfs:label "차상민"@ko .`
  - 이를 통해 그래프 데이터베이스(Neo4j 등)나 외부 애플리케이션과의 유연한 데이터 연동을 보장합니다.

---

## 2. 온톨로지 스키마 설계

### 2.1 클래스 구조 (Classes)
조직의 계층과 인물, 직급을 구분할 수 있는 표준화된 클래스를 정의합니다.
- `Person`: 회사에 소속된 임직원을 나타내는 클래스.
- `Position`: 임직원이 보유한 직급을 정의하는 클래스 (대표, 전무, 상무, 팀장, 구성원).
- `OrganizationUnit`: 회사 내의 조직 단위를 나타내는 최상위 클래스.
  - `Company`: 최상위 회사 수준의 조직 (예: 파인트리).
  - `Headquarters`: 본부 수준의 조직 (경영지원본부, 전략본부, 영업본부, AX1본부, AX2본부, 온톨로지본부).
  - `Division`: 본부 하위의 부서 수준 조직 (W1에서는 미지정이나 확장성을 위해 정의).
  - `Center`: 센터 수준의 조직 (AI_CoE본부, AI_CoE).
  - `Lab`: 연구소 수준의 조직 (AI_Lab).

### 2.2 객체 속성 (Object Properties)
개체 간의 그래프 관계를 기술하며, 추론이 가능하도록 상호 관계성을 정의합니다.
- `hasLeader` (Domain: `OrganizationUnit` $\rightarrow$ Range: `Person`)
  - 조직의 책임자를 지정합니다.
- `leads` (Domain: `Person` $\rightarrow$ Range: `OrganizationUnit`)
  - 인물이 이끄는 조직을 지정하며, `hasLeader`와 역관계(Inverse)입니다.
- `hasMember` (Domain: `OrganizationUnit` $\rightarrow$ Range: `Person`)
  - 조직의 소속 임직원을 지정합니다.
- `memberOf` (Domain: `Person` $\rightarrow$ Range: `OrganizationUnit`)
  - 인물이 소속된 조직을 지정하며, `hasMember`와 역관계(Inverse)입니다.
- `hasSubUnit` (Domain: `OrganizationUnit` $\rightarrow$ Range: `OrganizationUnit`)
  - 조직 내의 하위 조직을 지정합니다.
- `subUnitOf` (Domain: `OrganizationUnit` $\rightarrow$ Range: `OrganizationUnit`)
  - 조직이 속한 상위 조직을 지정하며, `hasSubUnit`과 역관계(Inverse)입니다.
- `hasPosition` (Domain: `Person` $\rightarrow$ Range: `Position`)
  - 인물이 보유한 직급을 연결합니다.

### 2.3 데이터 속성 (Data Properties)
개체의 리터럴 속성값을 표현합니다.
- `displayName` (Range: `xsd:string`): Protege나 웹 UI에서 표시될 다국어 기본 이름입니다.
- `reportedHeadcount` (Domain: `OrganizationUnit`, Range: `xsd:integer`): 조직도에 표기된 해당 조직의 공식 인원수입니다.
- `year` (Range: `xsd:integer`): 조직도의 개편 연도를 나타내며, 시계열 조직 데이터 확장을 가능하게 합니다.

---

## 3. 추론 규칙 (Inference Rules) 설계

W1 단계의 핵심 목표는 Protege의 추론기(Reasoner, 예: HermiT)를 활용하여 선언되지 않은 암시적 관계를 자동으로 도출하는 것입니다.

### 3.1 역관계 (Inverse Properties)
관계를 양방향으로 선언하는 대신, 한쪽 방향의 사실만 기술하여도 추론 엔진이 반대 방향의 사실을 자동으로 생성합니다.
- `hasLeader` $\leftrightarrow$ `leads`
- `hasMember` $\leftrightarrow$ `memberOf`
- `hasSubUnit` $\leftrightarrow$ `subUnitOf`
- **효과**: `:OntologyHQ :hasLeader :ChaSangMin` 만 명시해도, `:ChaSangMin :leads :OntologyHQ` 가 자동으로 추론됩니다.

### 3.2 하위 속성 (SubProperty)
더 구체적인 관계가 더 넓은 관계의 부분집합임을 정의합니다.
- `hasLeader` $\sqsubseteq$ `hasMember`
- **효과**: 부서의 책임자(`hasLeader`)는 항상 그 부서의 일원(`hasMember`)이어야 합니다. 따라서 책임자 지정을 통해 멤버 소속이 자동으로 완성됩니다.

### 3.3 전이적 속성 (Transitive Properties)
조직의 깊은 계층 구조에서 상위 조직 경로 탐색을 원활하게 하기 위해 전이성 규칙을 반영했습니다.
- `subUnitOf` 및 `hasSubUnit`을 `owl:TransitiveProperty`로 지정.
- **효과**: `AI_Lab`이 `AI_CoE본부`에 속하고, `AI_CoE본부`가 `파인트리`에 속한다면, `AI_Lab`은 `파인트리`에 속하는 하위 조직(`subUnitOf`)이라는 사실이 자동으로 유도됩니다.

---

## 4. OCR 오인식 정정 사항 기록

원시 조직 이미지 텍스트 추출(OCR) 과정에서 발생한 오인식을 정정하여 온톨로지 인스턴스에 반영했습니다.

| OCR 오인식 텍스트 | 정정된 이름 (label) | 영문 인스턴스 ID | 직급/역할 |
| :--- | :--- | :--- | :--- |
| 차상인 | 차상민 | `:ChaSangMin` | 상무 (온톨로지본부장) |
| 임기연 | 엄기연 | `:EomGiYeon` | 상무 (AI_CoE본부장) |
| 경영진 | 정영진 | `:JeongYeongJin` | AX1본부 구성원 |
| 정지현 | 정지원 | `:JeongJiWon` | AX1본부 구성원 |
| 엄대열 | 엄대엽 | `:EomDaeYeop` | AX2본부 구성원 |
| 송원창 | 홍원경 | `:HongWonGyeong` | 온톨로지본부 구성원 |
| 김현주 | 김혁주 | `:KimHyeokJu` | 온톨로지본부 구성원 |

---

## 5. 향후 확장 로드맵 (W2 ~ W5)

본 온톨로지는 차후 단계에서 다음과 같이 연계 및 고도화될 예정입니다.

```mermaid
graph TD
    W1[W1: Protege & OWL/TTL] --> W2[W2: RDF Triple Store & SPARQL 쿼리 구현]
    W2 --> W3[W3: Neo4j & Cypher 그래프 전환]
    W3 --> W4[W4: GraphRAG 지식 검색 기반 구축]
    W4 --> W5[W5: PoC 웹 인터페이스 개발]
```

1. **W2 (RDF/SPARQL)**:
   - Jena Fuseki 혹은 RDF4J 트리블스토어에 `org-2026.ttl`을 적재하고, REST API 및 SPARQL 엔드포인트를 통해 조직 구조를 질의합니다.
2. **W3 (Neo4j/Cypher)**:
   - 관계형 데이터를 온톨로지 기반 그래프로 매핑하여 Neo4j에 Import합니다.
   - `subUnitOf`의 Transitive 속성을 Cypher의 가변 길이 패턴(e.g. `[:SUB_UNIT_OF*]` )으로 매핑하여 복잡한 조직 계층을 초고속으로 조회합니다.
3. **W4 (GraphRAG)**:
   - LLM이 회사 조직 구조에 대해 질문을 받았을 때(예: "차상민 상무 밑에 있는 사람 다 알려줘"), 온톨로지 그래프 경로를 컨텍스트로 제공하여 환각(Hallucination) 없는 RAG(Retrieval-Augmented Generation)를 구현합니다.
4. **W5 (PoC 서비스)**:
   - React/Next.js 기반 시각화 대시보드를 구축하여 인사이트를 제공합니다.

### 5.1 데이터 검증 확장 (SHACL/SPARQL 검증)
- W1 단계에서는 OWL Reasoner를 통해 개념적 모순(Consistency Check)만 검증합니다.
- 향후 데이터 품질 관리 단계에서 다음 검증 항목은 **SHACL(Shapes Constraint Language)** 또는 **SPARQL ASK/SELECT** 쿼리로 확장 구현할 예정입니다.
  - **인원수 정합성 검증**: 실제 소속 인원(Person 수)의 합과 조직 인스턴스의 `reportedHeadcount` 수치가 일치하는지 여부.
  - **필수값 검증**: 모든 `Person`은 반드시 1개 이상의 `hasPosition` 관계를 가여야 하며, `OrganizationUnit`은 반드시 1명 이상의 `hasLeader`를 지녀야 함을 보장.
