from load import *
L = load()
for lang in 'AB':
    ls = [l for l in L if l['lang']==lang]
    toks = [t for l in ls for s in l['segments'] for t in s if t]
    c = C.Counter(toks); n=len(toks)
    H = ent(c); mm = H + (len(c)-1)/(2*n*math.log(2))
    coll = sum((v/n)**2 for v in c.values())
    # glyph count
    print(lang, 'tokens', n, 'types', len(c), 'H_plugin %.2f'%H, 'MillerMadow %.2f'%mm, 'collision %.4f -> %.2f bits'%(coll, -math.log2(coll)),
          'mean len %.2f'%(sum(map(len,toks))/n), 'bits/glyph %.2f'%(H/(sum(map(len,toks))/n)))
    pages = C.Counter(l['page'] for l in ls)
    print('  pages', len(pages), 'lines', len(ls), 'tokens/line %.1f'%(n/len(ls)), 'tokens/page %.0f'%(n/len(pages)))
    print('  top', c.most_common(12))
lab = labels()
lt = [t for l in lab for t in l['toks']]
print('labels records', len(lab), 'tokens', len(lt), 'types', len(set(lt)), 'tok per record', C.Counter(len(l['toks']) for l in lab).most_common(6))
print('label mean len %.2f'%(sum(map(len,lt))/len(lt)))
