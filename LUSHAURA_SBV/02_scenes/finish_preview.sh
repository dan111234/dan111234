#!/bin/bash
# 빠진 프레임을 채우고, 겹침 검사 -> 편집 -> QA 까지. 사용: finish_preview.sh meishi MEISHI B
cd "$(dirname "$0")/.."; P=$1; N=$2; H=$3; D=03_frames/${P}_preview; O=04_final/preview/${N}_hook${H}_preview_540p.mp4
02_scenes/render_preview.sh $P; python3 02_scenes/overlap.py $P $H $D/A $D/B
python3 02_scenes/assemble.py $P $H 960x540 $D/A $D/B $O 6M && python3 02_scenes/qa.py $P $H $O --preview
