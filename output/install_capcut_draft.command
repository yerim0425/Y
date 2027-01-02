#!/bin/zsh
# 캡컷 드래프트 설치 스크립트 (맥)
# 사용: 이 파일을 zip에서 나온 '소비결산템_5가지' 폴더와 같은 위치에 두고 더블클릭
#   (또는 터미널에서: zsh install_capcut_draft.command "/경로/소비결산템_5가지")
# 하는 일: 캡컷 종료 확인 → 드래프트 폴더 복사 → draft_fold_path/draft_root_path 설정
#          → root_meta_info.json 백업 후 목록에 추가
set -e
SRC="${1:-$(dirname "$0")/소비결산템_5가지}"
ROOT="$HOME/Movies/CapCut/User Data/Projects/com.lveditor.draft"

if [ ! -d "$SRC" ]; then echo "드래프트 폴더를 못 찾았어요: $SRC"; exit 1; fi
if pgrep -x CapCut >/dev/null; then echo "캡컷을 먼저 완전히 종료해 주세요 (⌘Q). 그 다음 다시 실행하세요."; exit 1; fi
if [ ! -d "$ROOT" ]; then
  echo "캡컷 프로젝트 폴더가 기본 위치에 없어요: $ROOT"
  echo "캡컷 설정 → 프로젝트 저장 위치에 적힌 경로를 붙여넣고 엔터:"
  read ROOT
  [ -d "$ROOT" ] || { echo "그 경로가 없어요: $ROOT"; exit 1; }
fi
if ! command -v python3 >/dev/null; then echo "python3가 필요해요. 터미널에서 'xcode-select --install' 후 다시 실행하세요."; exit 1; fi

NAME="$(basename "$SRC")"
DEST="$ROOT/$NAME"
if [ -e "$DEST" ]; then DEST="$ROOT/${NAME}_$(date +%H%M%S)"; NAME="$(basename "$DEST")"; fi
cp -R "$SRC" "$DEST"
[ -f "$DEST/materials/user_edit.mov" ] || echo "주의: materials/user_edit.mov 영상이 아직 없어요. 나중에 넣어도 돼요."

python3 - "$DEST" "$ROOT" "$NAME" <<'PY'
import json, os, sys, time, shutil, uuid
dest, root, name = sys.argv[1:4]
now_us = int(time.time() * 1_000_000)
mp = os.path.join(dest, "draft_meta_info.json")
m = json.load(open(mp, encoding="utf-8"))
m.update(draft_fold_path=dest, draft_root_path=root, draft_name=name,
         draft_id=m.get("draft_id") or str(uuid.uuid4()).upper(),
         tm_draft_create=now_us, tm_draft_modified=now_us,
         draft_cover="draft_cover.jpg")
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False)

rp = os.path.join(root, "root_meta_info.json")
if os.path.exists(rp):
    shutil.copy2(rp, rp + f".backup_{time.strftime('%Y%m%d_%H%M%S')}")
    r = json.load(open(rp, encoding="utf-8"))
else:
    r = {"all_draft_store": [], "draft_ids": 0, "root_path": root}
store = r.setdefault("all_draft_store", [])
store[:] = [e for e in store if e.get("draft_fold_path") != dest]
entry = {
    "draft_cloud_last_action_download": False, "draft_cloud_purchase_info": "",
    "draft_cloud_template_id": "", "draft_cloud_tutorial_info": "", "draft_cloud_videocut_purchase_info": "",
    "draft_cover": os.path.join(dest, "draft_cover.jpg"),
    "draft_fold_path": dest, "draft_id": m["draft_id"], "draft_is_ai_shorts": False,
    "draft_is_invisible": False, "draft_json_file": os.path.join(dest, "draft_info.json"),
    "draft_name": name, "draft_new_version": "", "draft_root_path": root,
    "draft_timeline_materials_size": 0, "draft_type": "", "tm_draft_cloud_completed": "",
    "tm_draft_cloud_modified": 0, "tm_draft_create": now_us, "tm_draft_modified": now_us,
    "tm_draft_removed": 0, "tm_duration": m.get("tm_duration", 0),
}
store.insert(0, entry)
r["draft_ids"] = r.get("draft_ids", 0) + 1
json.dump(r, open(rp, "w", encoding="utf-8"), ensure_ascii=False)
print("완료:", dest)
PY
echo "이제 캡컷을 켜면 프로젝트 목록에 '$NAME'이 보여요."
