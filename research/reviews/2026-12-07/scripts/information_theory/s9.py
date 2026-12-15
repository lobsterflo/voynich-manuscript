from load import *
L = load()
for lang in 'AB':
    toks = [t for l in L if l['lang'] == lang for s in l['segments'] for t in s if t]
    t3 = [t for t in toks if len(t) >= 2]
    H = ent(C.Counter(t3)); Hs = ent(C.Counter(t[1:] for t in t3)); He = ent(C.Counter(t[:-1] for t in t3)); Hb = ent(C.Counter(t[1:-1] for t in t3))
    print(lang, 'tokens>=2: H(token) %.2f  H(strip first) %.2f -> H(first|rest) %.2f ; H(strip last) %.2f -> H(last|rest) %.2f ; H(strip both) %.2f' % (H, Hs, H-Hs, He, H-He, Hb),
          'types', len(set(t3)), 'stems(strip first)', len(set(t[1:] for t in t3)), 'bodies', len(set(t[1:-1] for t in t3)))
    # first glyph given rest: for stems with >=5 tokens, entropy of first glyph
    by = C.defaultdict(C.Counter)
    for t in t3: by[t[1:]][t[0]] += 1
    n = sum(sum(c.values()) for c in by.values() if sum(c.values()) >= 5)
    print('   stems with >=5 tokens cover %.2f of tokens; mean H(first | stem) on them %.2f bits' % (n/len(t3), sum(sum(c.values())*ent(c) for c in by.values() if sum(c.values()) >= 5)/n))
