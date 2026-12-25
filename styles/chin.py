"""턱 아래 자막 위치 계산기 (김여름 규칙: 얼굴 절대 가리지 않기, 자막은 항상 턱 밑).

사용:
  python3 chin.py VIDEO START END            -> 그 구간 자막을 둘 y (1080x1920 기준, 자막 '윗선')
  python3 chin.py --image FRAME.png          -> 한 장면의 턱 y
모듈로 쓰면 caption_top(video, start, end) 사용.
"""
import sys, cv2

W, H = 1080, 1920
GAP = 40          # 턱과 자막 사이 여백(px)
DEFAULT = 1150    # 얼굴을 못 찾으면 쓰는 기본 윗선
_fc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
_pc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_profileface.xml')

def chin_y(img):
    """프레임에서 가장 큰 얼굴의 턱 y(1080x1920 좌표). 없으면 None."""
    img = cv2.resize(img, (W, H))
    g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    faces = []
    for c in (_fc, _pc):
        faces += list(c.detectMultiScale(g, 1.1, 6, minSize=(140, 140)))
    faces += [(W - x - w, y, w, h) for x, y, w, h in _pc.detectMultiScale(cv2.flip(g, 1), 1.1, 6, minSize=(140, 140))]
    if not len(faces):
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return int(y + h * 1.12)  # 검출 박스 아래 + 턱 끝 보정

def caption_top(video, start, end, step=0.25):
    """구간 [start,end] 동안 모든 샘플 프레임의 턱 중 가장 낮은 곳 + 여백."""
    cap = cv2.VideoCapture(video)
    ys, t = [], start
    while t <= end + 1e-6:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        if ok:
            c = chin_y(f)
            if c is not None:
                ys.append(c)
        t += step
    cap.release()
    return max(ys) + GAP if ys else DEFAULT

if __name__ == '__main__':
    if sys.argv[1] == '--image':
        print(chin_y(cv2.imread(sys.argv[2])))
    else:
        print(caption_top(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])))
