"""What is painted on Swan's shield, drawn once and used both as relief and as paint: a swan with its wings raised, the chalice, and the scrolls of the border.
Both signs are real. In 1441 the town of Zwickau ordered forty shields from Chomutov in Bohemia, each with a swan on it; and the chalice was the Hussites' own sign, because they
gave the wine to everyone. The two belong together: Jan Hus, whose name means goose, is said to have promised that after the goose they burned would come a swan."""
from ornament import *

def _flip(p): return A(p, float) * [-1, 1] + [1, 0]
_TIPS = [(.700, .985), (.800, .955), (.880, .885), (.930, .790), (.945, .685), (.925, .580), (.870, .485), (.790, .410)]   # where the long feathers of one wing end
_ROOT = [(.615, .700), (.640, .690), (.655, .670), (.660, .640), (.655, .605), (.640, .570), (.620, .535), (.600, .500)]
def _wing(d, pen):
    for f in (lambda p: p, _flip):
        for a, b in zip(_ROOT, _TIPS): m = (A(a) + b) / 2 + A([.020, -.030]); pen(d, f(bez(a, m, b)))
NECK = bez((.505, .440), (.455, .560), (.610, .640), (.560, .770), (.545, .850), (.470, .875), (.450, .838), n=120)
def _swan(d):
    _wing(d, lambda d, p: d.line(p, [(0, .070), (.55, .078), (.85, .062), (1, .020)]))
    for f in (lambda p: p, _flip): d.fill(f(np.concatenate([bez((.52, .44), (.56, .62), (.60, .78), (.655, .80)), bez((.655, .80), (.72, .72), (.72, .56), (.62, .44))])))
    for x in (-.085, 0, .085): d.line(bez((.5 + x * .3, .30), (.5 + x * .8, .18), (.5 + x * 1.35, .06 + abs(x) * .5)), [(0, .09), (.6, .085), (1, .025)])   # the tail
    d.fill(np.concatenate([bez((.5, .58), (.69, .52), (.63, .24), (.5, .17)), bez((.5, .17), (.37, .24), (.31, .52), (.5, .58))]))
    d.line(NECK, .118, on=0); d.line(NECK[:40], .090); d.line(NECK, [(0, .110), (.25, .074), (.75, .056), (.88, .074), (1, .060)])
SWAN = Pattern(_swan)
def _quill(d):   # the gaps between the feathers, the edge of the breast, the scales on it
    _wing(d, lambda d, p: d.line(p + [.030, -.022] if p[-1, 0] > .5 else p + [-.030, -.022], [(0, .004), (.5, .014), (1, .004)]))
    for f in (lambda p: p, _flip): d.line(f(bez((.665, .775), (.735, .66), (.700, .52), (.615, .44))), .013, .008); d.line(f(bez((.575, .60), (.640, .48), (.600, .28), (.515, .185))), .013, .006)
    for y, n in ((.45, 3), (.38, 4), (.31, 3), (.24, 2)):
        for i in range(n): x = .5 + (i - (n - 1) / 2) * .052; d.line(bez((x - .023, y + .012), (x, y - .022), (x + .023, y + .012)), .008)
QUILL = Pattern(_quill)
def _beak(d): d.fill([(.452, .872), (.405, .815), (.352, .752), (.372, .742), (.440, .772), (.486, .822)])
BEAK = Pattern(_beak)
def _cup(d):
    s = lambda p: np.concatenate([p, _flip(p)[::-1]]); d.fill(s(np.concatenate([bez((.5, .44), (.64, .46), (.80, .62), (.80, .95)), [(.5, .95)]]))); d.line(np.stack([np.linspace(.16, .84, 90), np.full(90, .945)], 1), .055)   # bowl and lip
    d.fill([(.455, .48), (.545, .48), (.535, .14), (.465, .14)]); d.fill(s(bez((.5, .40), (.64, .395), (.64, .285), (.5, .28)))); d.fill(s(np.concatenate([bez((.5, .25), (.56, .17), (.66, .12), (.80, .085)), [(.80, .03), (.5, .03)]])))
CUP = Pattern(_cup)
def _scroll(d):   # a stem that waves along, and a curl in each of its bends
    u = np.linspace(0, 1, 400); d.line(np.stack([u, .5 + .33 * np.sin(2 * pi * u)], 1), .070)
    for x, s in ((.25, 1), (.75, -1)): d.line(spiral(x + .01, .5 - .10 * s, .215, -.02 * pi, 1.28 * s, end=.18), [(0, .065), (.5, .075), (1, .060)]); d.dot(x + .01 + .03, .5 - .10 * s, .052); d.leaf(x + .17, .5 - .02 * s, -.30 * s * pi, .20, .085, .5 * s, cut=False)
SCROLL = Pattern(_scroll, True)
if __name__ == '__main__':
    import sys; v, u = np.mgrid[1:0:400j, 0:1:400j]; Image.fromarray(np.hstack([np.uint8(255 * (p(u.ravel(), v.ravel()).reshape(u.shape) > 0)) for p in (SWAN, QUILL, BEAK, CUP, SCROLL)])).save(sys.argv[1])
