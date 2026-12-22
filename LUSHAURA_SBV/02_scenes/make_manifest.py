import csv,pathlib
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[1]/'00_src'
D={ # 용도, 보이는 면, 안 보이는 면
'meishi/front_unkaku.png':('주인공 문양 텍스처 원본','앞면 전체, 금속 테두리, 손잡이','뒷면, 옆면, 내부'),
'meishi/front_songhak.png':('라인업 문양 텍스처','앞면 전체','뒷면, 옆면, 내부'),
'meishi/front_sipjangsaeng.png':('라인업 문양 텍스처 (판 위쪽에 옅은 반사)','앞면 전체','뒷면, 옆면, 내부'),
'meishi/main_unkaku_34.png':('손잡이 말림, 옆면 구조','앞면, 앞쪽 변, 오른쪽 옆면 일부','뒷면, 왼쪽 옆면'),
'meishi/open.png':('내부 구조 기준: 3마디 경첩, S자 턱','뚜껑 안쪽, 트레이, 명함','뚜껑 바깥, 바닥 음각'),
'meishi/ref_thickness.jpg':('두께 비율, 바닥 음각 참고 (한국어 글자 있음, 화면 사용 금지)','내부 3/4, 앞쪽 변','바깥 문양'),
'mirror/01_N_maehwa.png':('주인공 문양 텍스처 원본','앞커버, 경첩, 걸쇠','반대쪽 커버, 옆면, 거울'),
'mirror/02_N_kkotnabi.png':('라인업 문양','앞커버','반대쪽, 옆면'),
'mirror/03_N_chochungdo.png':('라인업 문양','앞커버','반대쪽, 옆면'),
'mirror/04_K_nabi_white.png':('라인업 문양','앞커버','반대쪽, 옆면'),
'mirror/05_K_mokdan_white.png':('라인업 문양','앞커버','반대쪽, 옆면'),
'mirror/open_mirror.jpg':('열린 형태, 양면 거울 (글자 합성됨)','거울 2면, 경첩','커버 바깥'),
'mirror/five_patterns.png':('반대쪽 커버 은색 질감 (글자 합성됨)','앞커버 5종, 반대쪽 커버','거울'),
'mirror/ref_hinge_side.jpg':('경첩, 옆면 2단 (타사 책 글자 보임, 화면 사용 금지)','거울, 옆면, 경첩','반대쪽 커버'),
'card/3_yong.png':('주인공 문양 텍스처 원본 (선물 상자 안)','정면 문양판, 테두리','뒷면, 옆면'),
'card/1_yong.png':('카드 나온 상태, 레버 위치 (카드에 WOW 로고, 화면 사용 금지)','정면 3/4, 오른쪽 레버, 카드','뒷면'),
'card/4_howto.png':('동작 순서 (글자, 손 있음)','카드 나오는 변, 레버 변','뒷면'),
'card/3_songhak.png':('라인업 문양','정면 문양판','뒷면, 옆면'),
'jbox/1_nabi_closed.png':('쌍합 닫힘: 윗면, 앞면 문양','윗면, 앞면, 오른쪽 면 일부(거의 무늬 없음)','왼쪽 면, 뒷면, 바닥'),
'jbox/2_nabi_open.png':('쌍합 열림, 서랍 구조','윗면, 서랍 면, 빨간 펠트','뒷면'),
'jbox/3_nabi_front.png':('완전히 펼친 정면: 서랍 4개 기준','서랍 면, 경첩, 받침','윗면, 뒷면'),
'jbox/s1_nabi_nukki.png':('배경 없는 원본: 윗면, 앞면, 오른쪽 면 문양','윗면, 앞면, 오른쪽 면','왼쪽 면, 뒷면, 바닥'),
'jbox/mini_1_hak.png':('라인업 학','윗면, 앞면, 왼쪽 면','오른쪽 면, 뒷면'),
'jbox/mini_songhak1.png':('라인업 송학','윗면, 앞면, 오른쪽 면 일부','왼쪽 면, 뒷면'),
'jbox/mini_1_mokdan.png':('라인업 목단','윗면, 앞면, 왼쪽 면','오른쪽 면, 뒷면'),
'jbox/mini_2_hak_top.png':('학 뚜껑 문양 텍스처','윗면','옆면 전부'),
'jbox/mini_2_songhak_top.png':('송학 뚜껑 문양 텍스처','윗면','옆면 전부'),
'jbox/mini_2_mokdan_top.png':('목단 뚜껑 문양 텍스처','윗면','옆면 전부'),
'pen/2_yong.png':('주인공 용 문양 확대 원본','아래 몸체 정면 약 +-60도','뒤쪽 문양'),
'pen/3_yong.png':('펜 전체 비율','클립 쪽 전체','뒤쪽'),
'pen/1_yong.png':('케이스에 담긴 모습','펜 정면, 케이스 안쪽','케이스 뚜껑'),
'pen/2_kkothak.png':('라인업 문양','아래 몸체 정면','뒤쪽'),
'pen/2_maehwa_white.png':('라인업 문양','아래 몸체 정면','뒤쪽'),
'pen/2_maehwa_red.png':('라인업 문양','아래 몸체 정면','뒤쪽'),
'pen/ref_inhand.gif':('옆면 문양, 실제 반짝임 (82프레임, 손과 책 글자 있음)','회전하는 펜','-'),
'pen/ref_case_open.png':('실제 케이스 확인 (담긴 펜은 다른 모델)','케이스 안쪽, 리본 고정띠, 뚜껑 안','케이스 바깥')}
rows=[]
for p in sorted(x for x in R.rglob('*') if x.is_file() and x.parent!=R):
    k=str(p.relative_to(R)); w,h=Image.open(p).size; rows.append([k,f'{w}x{h}',*D[k]])
assert len(rows)==len(D)
csv.writer(open(R/'asset_manifest.csv','w',encoding='utf-8-sig',newline='')).writerows([['파일','해상도','용도','보이는 면','안 보이는 면']]+rows); print(len(rows))
