import numpy as np
from analysis import campaign,size,decision,difference,rollout,cuped,geo,qini


def test_power_and_units():
    assert size(.04,.005)>size(.04,.01)>0
    assert difference([1,1,0,0],[1,1,0,0])==(1,1,1)
    assert np.allclose(cuped([1,2,3],[1,2,3]),2)
    assert np.allclose(cuped([1,2,3],[0,0,0]),[1,2,3])


def test_imbalanced_assignment_blocks_release():
    d = campaign()
    d.loc[:12000,'t']=1
    a = decision(d)
    assert a['srm']<.01 and not a['ship']


def test_synthetic_recovery():
    d,_,m,balance,coverage = rollout()
    assert abs(d[0]-.8)<.2 and abs(m-.8)<.25
    assert abs(balance[:,1]).max()<.1 and coverage>.9
    rms,gap,weights = geo()
    assert rms<.3 and abs(gap-1.5)<.5 and np.isclose(weights.sum(),1)


def test_held_out_curve():
    x,y,r = qini(campaign(n=3000))
    assert len(x)==1201 and y[-1]==r[-1] and y[0]==0
