import cv2, numpy as np
def find_labels(bgr, y_min_white=1100):
    """Return mask + list of (type, cx, cy, w, h) for Coach's burned-in step chips."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv)
    m = np.zeros(h.shape, np.uint8); boxes = []
    yel = ((h >= 22) & (h <= 34) & (s > 150) & (v > 200)).astype(np.uint8)
    pur = ((h >= 125) & (h <= 152) & (s > 110) & (v > 90)).astype(np.uint8)
    for name, comp, mn in (("yellow", yel, 250), ("purple", pur, 1500)):
        comp = cv2.morphologyEx(comp, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(comp)
        for k in range(1, n):
            x, y, w, hh, a = st[k]
            if a > mn and w < 800 and hh < 450 and y > 700:
                m[y:y + hh, x:x + w] = 1; boxes.append((name, x + w / 2, y + hh / 2, w, hh))
    wht = ((v > 225) & (s < 50)).astype(np.uint8); wht[:y_min_white] = 0
    wht = cv2.morphologyEx(wht, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht)
    for k in range(1, n):
        x, y, w, hh, a = st[k]
        if 40 < w < 220 and 60 < hh < 240 and a > 0.45 * w * hh:
            inner = v[y + hh // 5:y + 4 * hh // 5, x + w // 5:x + 4 * w // 5]
            if inner.size and (inner < 100).mean() > 0.06:
                m[y:y + hh, x:x + w] = 1; boxes.append(("white", x + w / 2, y + hh / 2, w, hh))
    return cv2.dilate(m, np.ones((17, 17), np.uint8)), boxes

def delabel(bgr):
    m, boxes = find_labels(bgr)
    if m.sum() == 0: return bgr, boxes
    return cv2.inpaint(bgr, m * 255, 9, cv2.INPAINT_TELEA), boxes
