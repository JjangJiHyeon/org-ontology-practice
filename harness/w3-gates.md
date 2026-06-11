# 회사 조직 온톨로지 W3 품질 관문 (Quality Gates)

본 문서는 W3 LPG · Cypher 실습의 완료 조건(Quality Gates)을 정의합니다. 모든 관문이 통과(PASS)되어야 작업이 성공적으로 완료된 것으로 간주합니다.

## 품질 관문 리스트

### Gate 1: W1/W2 Freeze 상태 유지
- **설명**: W1/W2 실습의 기존 기능 및 검증 스크립트가 온전히 동작해야 합니다.
- **검증 방법**:
  - `python scripts/run_w1_checks.py` 실행 결과 `PASS`
  - `python scripts/run_w2_sparql.py` 실행 결과 `PASS`

### Gate 2: RDF → LPG export 성공
- **설명**: `ontology/org-2026.ttl` RDF 데이터를 LPG 구조인 노드와 관계 JSON 파일로 내보내기가 성공적으로 수행되어야 합니다.
- **검증 방법**:
  - `python scripts/export_w3_lpg.py` 실행 성공
  - `data/w3-nodes.json` 및 `data/w3-relationships.json` 파일 생성 완료

### Gate 3: Neo4j seed Cypher 생성 성공
- **설명**: Neo4j Sandbox나 Desktop에서 로드 가능한 적재 및 클리어용 Cypher 스크립트가 정상적으로 생성되어야 합니다.
- **검증 방법**:
  - `neo4j/w3_seed.cypher` 및 `neo4j/w3_clear.cypher` 파일 생성 완료 및 `MERGE` 구문 정상 적용 확인

### Gate 4: queries/w3/*.cypher 8개 존재
- **설명**: 8대 CQ(Competency Question)에 대응하는 Cypher 쿼리 파일이 모두 지정된 경로에 존재해야 합니다.
- **검증 방법**:
  - `queries/w3/` 하위에 `cq1_member_of.cypher`부터 `cq8_org_path.cypher`까지 총 8개 파일 확인

### Gate 5: offline LPG CQ 검증 PASS
- **설명**: Neo4j 서버 접속 없이 로컬 JSON 데이터를 파싱하여 수행하는 오프라인 CQ 검증이 모두 통과해야 합니다.
- **검증 방법**:
  - `python scripts/run_w3_offline_checks.py` 실행 결과 `W3 offline LPG checks PASSED` 출력 확인

### Gate 6: unittest 전체 PASS
- **설명**: 전체 단위 테스트가 예외 없이 성공적으로 수행되어야 합니다.
- **검증 방법**:
  - `python -m unittest discover tests` 실행 결과 `OK`

### Gate 7: docs/w3-neo4j-cypher.md 작성 완료
- **설명**: W3 실습의 개념, 매핑 규칙, Cypher 쿼리 등을 상세히 정리한 기술 백서가 작성되어야 합니다.
- **검증 방법**:
  - `docs/w3-neo4j-cypher.md` 파일 존재 및 내용 확인

### Gate 8: README에 W3 실행 방법 추가
- **설명**: 사용자가 W3 실습 환경을 실행하고 검증할 수 있는 구체적인 명령어가 README에 명시되어야 합니다.
- **검증 방법**:
  - `README.md` 내에 W3 실행 및 테스트 안내 추가 여부 확인

### Gate 9: optional Neo4j live check 문서화
- **설명**: 실제 Neo4j DB를 사용한 적재 및 질의 검증 방법이 문서화되고, 환경변수가 주어지면 자동으로 연동 검증이 되어야 합니다.
- **검증 방법**:
  - `scripts/run_w3_neo4j.py` 및 관련 `.env.example` 준비 완료
