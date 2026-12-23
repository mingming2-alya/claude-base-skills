#!/bin/bash
# 斷網、沒有 Playwright 的情況下，把整包從頭跑一遍：先確認沒做的會被擋，再放上參考答案確認過得了。
# 用法：bash selftest.sh <deck-test 資料夾的複本>
set -u; D=$1; N=$(cd "$(dirname "$0")" && pwd)/netoff.py; R=$(cd "$(dirname "$0")" && pwd)/ref; cd "$D"
run() { env -u NODE_PATH DECK_FONT_CACHE=/tmp/none-$$ npm_config_cache=/tmp/none-$$ python3 "$N" "$@"; }
run python3 tools/setup_check.py || exit 1
for t in 0 1 2 3 4 5; do echo "== 任務 $t（還沒做）"; run python3 tools/judge.py $t start; run python3 tools/judge.py $t | head -6; done
cp $R/task0/storyboard.yaml work/task0/; cp $R/task1/deck.css work/task1/; cp $R/task2/pages.md work/task2/
cp $R/task3/*.html work/task3/slides/; cp $R/task4/*.html work/task4/slides/; cp $R/task4/*.html work/task5/slides/
printf '刺蝟\n鸚鵡\n2. 山羊\n烏龜\n孔雀\n駱駝\n' > work/read/answer.txt
for t in 0 1 2 3 4 5 read; do echo "== 任務 $t（放上參考答案）"; run python3 tools/judge.py $t; done
run python3 tools/collect.py
