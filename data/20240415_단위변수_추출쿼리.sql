--지역단위변수(0) 지역
--R114 내부 지역코드 (REPS, RIS 등에서 사용)
--select JK_NM1 as 도시, JK_NM2 as 구시군, JK_CODE AS 지역코드 from w93.modueum.eum.M_JK
--where jk_gb = 'A'
--and depth='2'
--and gubn=''

--정부부처에서 관리하는 지역코드
select '00' as 법정동코드, '전국' as 도시, null as 구시군
union all
select distinct left(법정동코드,2) as 법정동코드, 도시, null as 구시군 from dball.moduwww.modu.주소기본정보
where 레벨=1
union all
select distinct left(법정동코드,5) as 법정동코드, 도시, 구시군 from dball.moduwww.modu.주소기본정보
where 레벨=2

--지역단위변수(1) m2당가 (시세값 REPS의 가격동향)
SELECT A.JK_CODE, JK_NM1, JK_NM2, TD, m2당가 FROM 
(SELECT JK_CODE,JK_GB, LEFT(TD,6) AS TD,
CASE WHEN MM_QCAP <> 0 THEN ROUND(MM_AMCAP/MM_QCAP*100,0)
ELSE 0 END AS m2당가,
ROW_NUMBER() OVER (PARTITION BY JK_CODE, LEFT(TD,6) ORDER BY TD DESC) AS SEQ
 FROM [w92].[modueum].[eum].[M_APTHINDEX]
WHERE JK_GB = 'A'
AND LEN(JK_CODE) <= 5
and GB = '0'
and GRP_CODE ='00'
) AS A
JOIN [w92].[modueum].[eum].[M_JK] as B
on A.JK_GB = B.JK_GB
and A.JK_CODE = B.JK_CODE
where SEQ = 1
and jk_NM1 = '전국'

--지역단위변수(2) 인구추계 (통계청에서 5년마다 발표, *구시군별 인구추계는 국가통계포털>기관별통계>각시도별>시군구인구추계 가면 있음)
--210 서버에서 돌리기
SELECT prd_de AS 시점, C2_NM as 도시, DT AS 인구추계 FROM BT_DATA_LOAD.MODU.[DT_1BPB001_RAW]
WHERE LEFT(SEND_DE,4)='2022'
AND C1 = '1'
AND C3 = '0' AND C4 = '000'
AND C2_NM <> '전국'



--지역단위변수(3) 분양물량
select * 
into #T1
from (
select 도시, 구시군, 아파트코드, 
case when (len(left(replace(분양일,'.',''),6))<6) or 분양일 = ''
then left(입주연도,6) - 100  
else left(replace(분양일,'.',''),6) end as 시점, 총세대수
from modu.p_apt 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
and 사업형태 IN ('1','3')
union all
select 도시, 구시군, 아파트코드, 
case when (len(left(replace(분양일,'.',''),6))<6) or 분양일 = ''
then left(입주예정일,6) - 100  
else left(replace(분양일,'.',''),6) end as 시점, 총세대수
from modu.p_sale 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
and 사업형태 IN ('1','3')
union all 
select 도시, 구시군, 아파트코드, 
case when (len(left(replace(분양일,'.',''),6))<6) or 분양일 = ''
then left(입주예정일,6) - 100  
else left(replace(분양일,'.',''),6) end as 시점, 총세대수
from modu.p_bun 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
and 사업형태 IN ('1','3')) C

--지역단위변수(3) 분양물량
select 도시, 구시군, 시점, sum(총세대수) as 분양물량 from #t1
where 시점 is not null and len(시점) = 6
group by 도시, 구시군, 시점
order by 도시, 구시군, 시점


--종속변수(y) 실거래 평당가
SELECT A.JK_CODE, JK_NM1, JK_NM2, TD, 평당가 FROM 
(SELECT JK_CODE,JK_GB, LEFT(TD,6) AS TD,
CASE WHEN MM_QCAP <> 0 THEN ROUND(MM_AMCAP/MM_QCAP*100*3.3058,1)
ELSE 0 END AS 평당가,
ROW_NUMBER() OVER (PARTITION BY JK_CODE, LEFT(TD,6) ORDER BY TD DESC) AS SEQ
 FROM [w92].[modueum].[eum].[MS_APTHINDEX]
WHERE JK_GB = 'A'
AND LEN(JK_CODE) <= 5
and GB = '0'
and GRP_CODE ='00'
) AS A
JOIN [w92].[modueum].[eum].[M_JK] as B
on A.JK_GB = B.JK_GB
and A.JK_CODE = B.JK_CODE
where SEQ = 1

--데이터 후처리: 연간 입주물량 (REPS 공급동향>재고+입주예정물량)
select * 
into #T2
from (
select 도시, 구시군, 아파트코드, left(입주연도,4) as 시점, 총세대수
from modu.p_apt 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
union all
select 도시, 구시군, 아파트코드, left(입주예정일,4) as 시점, 총세대수
from modu.p_sale 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
union all 
select 도시, 구시군, 아파트코드, left(입주예정일,4) as 시점, 총세대수
from modu.p_bun 
where 아파트유형구분 IN ('1' , '2' , '3' , '4' , '9')
) C

--데이터 후처리: 연간 입주물량 (재고+입주예정)
select 도시, 구시군, 시점 as 연도, 입주물량 from (
select 도시, NULL as 구시군, 시점, sum(총세대수) as 입주물량 from #t2
where 시점 is not null and len(시점) = 4 and 시점 > 0
group by 도시, 시점
union all
select 도시, 구시군, 시점, sum(총세대수) as 입주물량 from #t2
where 시점 is not null and len(시점) = 4 and 시점 > 0
group by 도시, 구시군, 시점 ) X
order by 도시, 구시군, 시점