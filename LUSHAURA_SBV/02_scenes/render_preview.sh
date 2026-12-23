#!/bin/bash
# 미리보기 960x540. 이미 있는 프레임은 건너뛰므로 끊겨도 다시 실행하면 이어진다. 사용: render_preview.sh meishi
export PREF=FAST BNC=5   # 미리보기 전용 속도 설정
cd "$(dirname "$0")/.."; P=$1; D=03_frames/${P}_preview
HE=$(cd 02_scenes && python3 -c "import captions; print(captions.HOOK['$P'])")
for k in 0 1 2 3; do (
 python3 02_scenes/$P.py --frames 0-359 --every $k/4 --res 960x540 --samples 14 --threads 1 --out $D/A
 python3 02_scenes/$P.py --frames 0-$((HE-1)) --hook B --every $k/4 --res 960x540 --samples 14 --threads 1 --out $D/B
) > $D.$k.log 2>&1 & done; wait
echo "A $(ls $D/A | wc -l) B $(ls $D/B | wc -l)"
