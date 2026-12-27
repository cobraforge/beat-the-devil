import numpy as np, cv2, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
ST = np.array([[0, 0, 0, 0], [.06, .07, .004, .0], [.18, .34, .026, .002], [.36, .80, .13, .008], [.55, 1, .34, .03], [.74, 1, .62, .13], [.90, 1, .87, .44], [1, 1, .97, .80]])
def lut(e): return np.stack([np.interp(e, ST[:, 0], ST[:, i]) for i in (1, 2, 3)], -1)
def tone(I, k, g=1.0): return (1 - np.exp(-np.clip(I, 0, None)*k))**g
def crisp(I, k, amt=0.55, s=0.035):
    """tone, with the filaments brought out of the thick parts (each frame against its own soft copy)"""
    b = cv2.GaussianBlur(I.astype(np.float32), (0, 0), max(1.0, s*max(I.shape))); r = np.clip((I + 0.15)/(b + 0.15), 0.25, 2.2); return np.clip(tone(I, k)*(1 - amt + amt*r), 0, 1)
def load(n): return np.load(os.path.join(D, "sim_%s.npz" % n))["a"]
def show(I, k, h, g=1.0):
    e = crisp(I, k).astype(np.float32); e = cv2.resize(e, (int(e.shape[1]*h/e.shape[0]), h), interpolation=cv2.INTER_CUBIC); return (np.clip(lut(np.clip(e, 0, 1)), 0, 1)*255).astype(np.uint8)[..., ::-1]
def strip(ims, out, cols):
    h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); rows = -(-len(ims)//cols); O = np.full((rows*(h+4), cols*(w+4), 3), 60, np.uint8)
    for k, i in enumerate(ims): r, c = k//cols*(h+4), k % cols*(w+4); O[r:r+i.shape[0], c:c+i.shape[1]] = i
    cv2.imwrite(os.path.join(D, out), O)
if __name__ == "__main__":
    import sys; k = float(sys.argv[1]) if len(sys.argv) > 1 else 0.22
    a = load("column"); strip([show(a[i], k, 420) for i in range(0, 24, 2)], "f_col.png", 12)
    b = load("breath"); strip([show(b[i], k, 420) for i in range(1, 40, 4)], "f_br.png", 10)
    j = load("jet"); strip([show(j[i], k, 110) for i in range(0, 16, 2)], "f_jet.png", 3)
    s = load("blast"); strip([show(s[i], k, 220) for i in range(0, 20, 2)], "f_bl.png", 10)
    A = [cv2.imread(os.path.join(D, n)) for n in ("f_col.png", "f_br.png", "f_jet.png", "f_bl.png")]; W = max(x.shape[1] for x in A); cv2.imwrite(os.path.join(D, "v.png"), np.vstack([np.pad(x, ((0, 6), (0, W - x.shape[1]), (0, 0))) for x in A]))
