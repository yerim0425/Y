"""H 스타일 오프닝용 '댓글 캡처' 카드 PNG 생성 (1080x1920 영상에 overlay).
사용: python3 comment_card.py "댓글 내용" out.png [폭=840]
흰 사각형 + 분홍 프로필 원 + 진회색 글씨 + 오른쪽 위 ⋮ (레퍼런스: 타투 모델 영상)
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__))
text, out = sys.argv[1], sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 840
f = ImageFont.truetype(os.path.join(here, 'fonts/Pretendard-Medium.otf'), 30)
x0, pad, av = 135, 26, 88
# 줄바꿈: 폭에 맞춰 글자 단위로 자름
lines, cur = [], ''
for ch in text:
    if f.getlength(cur + ch) > W - x0 - 40:
        lines.append(cur); cur = ch
    else:
        cur += ch
lines.append(cur)
H = max(av + 2 * pad, pad * 2 + 44 * len(lines))
im = Image.new('RGBA', (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
cy = H // 2; d.ellipse((24, cy - av // 2, 24 + av, cy + av // 2), fill=(232, 63, 120))
d.ellipse((24 + av * .33, cy - av * .30, 24 + av * .67, cy + av * .04), fill=(250, 192, 215))   # 머리
d.chord((24 + av * .18, cy + av * .08, 24 + av * .82, cy + av * .70), 180, 360, fill=(250, 192, 215))  # 어깨
for i in range(3): d.ellipse((W - 26, 18 + i * 10, W - 20, 24 + i * 10), fill=(40, 40, 40))
ty = (H - 44 * len(lines)) // 2 + 4
for i, l in enumerate(lines): d.text((x0, ty + i * 44), l, font=f, fill=(35, 35, 35))
im.save(out)
