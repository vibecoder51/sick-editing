"""ug_fix.py: v5 base bug fix. Coach's source frames F235-F239 still show his exploding outro letters (N, B, 3, e, s, 4, P,
a stray "2") and, at F235, the dark remnant of his "2" label box once the re-animated label has ended. Mask = small white
glyphs with a dark outline (his caption style), outside his "Coach @CoachPro" credit band, + the box remnant; cv2 TELEA."""
import cv2, numpy as np
CRED = (690, 800)
def glyph_mask(im, f):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); v, s = hsv[..., 2], hsv[..., 1]
    white = ((v > (105 if f == 238 else 150)) & (s < 90)).astype(np.uint8)
    dark = (v < 80).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    m = np.zeros(white.shape, np.uint8)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (15 <= a <= 6000) or w > 160 or h > 160: continue
        if CRED[0] <= y + h / 2 <= CRED[1]: continue
        if y < 140: continue                                   # ceiling lights
        comp = (lab[max(0, y - 8):y + h + 8, max(0, x - 8):x + w + 8] == i).astype(np.uint8)
        ring = cv2.dilate(comp, np.ones((9, 9), np.uint8)) - comp
        dk = dark[max(0, y - 8):y + h + 8, max(0, x - 8):x + w + 8]
        if ring.sum() and (dk * ring).sum() / ring.sum() > 0.45:
            m[max(0, y - 8):y + h + 8, max(0, x - 8):x + w + 8] |= comp
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    if f == 236:                                               # the stray "2": its dark outline/shadow on the floor
        roi = np.zeros_like(m); roi[1640:1810, 540:770] = 1
        m |= cv2.dilate(((v < 150) & (roi > 0)).astype(np.uint8), np.ones((15, 15), np.uint8))
    if f == 235:                                               # dark label-box remnant on the floor
        roi = np.zeros_like(m); roi[1640:1810, 470:640] = 1
        d = ((v < 110) & (roi > 0)).astype(np.uint8)
        m |= cv2.dilate(d, np.ones((13, 13), np.uint8))
    return m
HOLD = {235: 234, 238: 237}   # F235: letters explode over his head/ball; F238: faint letters + one on his shorts -> hold the clean neighbour
def fix(im, f, f_req=None):
    """f = the frame whose pixels these are; f_req = the frame the timeline asked for (HOLD may have swapped it)."""
    if f_req == 235:                                           # F234 shown for F235: its label-box remnant is bare now
        v = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 2]; roi = np.zeros(v.shape, np.uint8); roi[1640:1810, 470:640] = 1
        m = cv2.dilate(((v < 110) & (roi > 0)).astype(np.uint8), np.ones((13, 13), np.uint8))
        return cv2.inpaint(im, m * 255, 6, cv2.INPAINT_TELEA) if m.sum() else im
    if not (236 <= f <= 239) or f in HOLD: return im
    m = glyph_mask(im, f)
    if m.sum() == 0: return im
    return cv2.inpaint(im, m * 255, 6, cv2.INPAINT_TELEA)
