#!/bin/bash
# 그래픽카드 없는 클라우드에서 1080p 최종 렌더. 네 갈래로 나눠 그리고, 한 편이 끝날 때마다 합성과 검사까지 한다.
# 이미 있는 프레임은 건너뛰므로 꺼졌으면 다시 실행하면 된다. 두 번 실행해도 하나만 돈다. 사용: render_cloud.sh [제품 ...]
cd "$(dirname "$0")/.."; exec 9>03_frames/.cloud.lock; flock -n 9 || { echo "이미 돌고 있음"; exit 0; }
export SAMPLES=${SAMPLES:-128} ALLOW_CPU=1
for P in ${@:-meishi mirror card jbox pen}; do
 [ -e 03_frames/$P/.done ] && continue; mkdir -p 03_frames/$P/A 03_frames/$P/B
 HE=$(cd 02_scenes && python3 -c "import captions; print(captions.HOOK['$P'])")
 python3 - $P <<'Y'
import cv2,pathlib,sys   # 꺼질 때 쓰다 만 그림은 지워 다시 그리게 한다
for f in sorted(pathlib.Path('03_frames',sys.argv[1]).glob('[AB]/*.png'),key=lambda p:p.stat().st_mtime)[-8:]:
    if cv2.imread(str(f),-1) is None: f.unlink(); print('다시 그림',f)
Y
 for k in 0 1 2 3; do (
  python3 02_scenes/$P.py --frames 0-359 --every $k/4 --res 1920x1080 --samples $SAMPLES --threads 1 --out 03_frames/$P/A
  python3 02_scenes/$P.py --frames 0-$((HE-1)) --hook B --every $k/4 --res 1920x1080 --samples $SAMPLES --threads 1 --out 03_frames/$P/B
 ) >> 03_frames/$P.$k.log 2>&1 9>&- & done; wait
 python3 02_scenes/render_final.py $P >> 03_frames/$P.final.log 2>&1 9>&- && touch 03_frames/$P/.done
done
