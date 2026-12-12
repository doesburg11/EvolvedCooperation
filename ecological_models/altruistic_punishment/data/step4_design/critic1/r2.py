import numpy as np
rng=np.random.default_rng(1)
for name in 'AC':
    R=np.load(f'stat_{name}_0.25.npz'); O=np.load(f'stat_{name}_0.45.npz')
    def flat(Z):
        n=Z['ns'].ravel(); G=Z['Gs'].ravel(); k=n>0; return n[k],G[k]
    nR,GR=flat(R); nO,GO=flat(O)
    i=rng.integers(0,nR.size,400000); j=rng.integers(0,nO.size,400000)
    wG=0.5*(1+GR[i]-GO[j]); SR=nR[i]/32*GR[i]; SO=nO[j]/32*GO[j]; wS=np.clip(0.5*(1+SR-SO),0,1)
    wN=nR[i]/(nR[i]+nO[j])
    print(name,'R beats O: grass-only %.3f  S %.3f  numbers %.3f'%(wG.mean(),wS.mean(),wN.mean()))
    print('  share of pairs where O-group has MORE grass than R-group: %.3f ; O smaller than 12: %.3f ; corr(n,G) in O: %.2f, in R: %.2f'%((GO[j]>GR[i]).mean(),(nO<12).mean(),np.corrcoef(nO,GO)[0,1],np.corrcoef(nR,GR)[0,1]))
    # same-type pairs: how much does the rule reward small groups? P(smaller group wins) R vs R
    i2=rng.integers(0,nR.size,400000)
    small_is_i=nR[i]<nR[i2]
    wg=0.5*(1+GR[i]-GR[i2]); ws=np.clip(0.5*(1+nR[i]/32*GR[i]-nR[i2]/32*GR[i2]),0,1)
    print('  R vs R, P(smaller group wins): grass-only %.3f  S %.3f ; sd of win prob grass %.3f S %.3f'%(wg[small_is_i].mean(),ws[small_is_i].mean(),wg.std(),ws.std()))
    # mean size of winner copy relative: expected size of the group that wins (R vs R)
    for lab,w in (('grass',wg),('S',ws)):
        ew=(w*nR[i]+(1-w)*nR[i2]).mean(); print('   mean size of winner under',lab,'%.2f (mean group %.2f)'%(ew,nR.mean()))
# individual- vs group-weighted D share when a share f of groups is all-D (sizes 25 vs 32)
for f in (0.2,0.25,0.3,0.35):
    print('f groups D',f,'-> individual-weighted D %.3f'%(25*f/(25*f+32*(1-f))))
