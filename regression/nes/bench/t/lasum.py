import numpy as np, sys
# columns: f,4E,wx,wy,pose,cam,lx,top,feet,bx,by
for s in ('up','held','rel'):
    V=np.load(f'la_v053_{s}.npy'); P5=np.load(f'la_p5_{s}.npy'); P6=np.load(f'la_p6_{s}.npy')
    # landing ticks in v053: pose changes from $12 (air) to a ground pose and world Y stops
    L=[i for i in range(61,len(V)) if V[i,1]==1 and V[i-3,4]==0x12 and V[i,4]!=0x12]
    print(f'=== {s}: landing frames (v053, first frame showing the landed tick): {L}')
    for li in L[:2]:
        print(' frame  v053:wx wy pose|feet lx bgdx   P5: feet lx bgdx   P6: feet lx bgdx')
        for i in range(li-7,li+8):
            if i>=len(V): break
            print(f' {i:4d} {V[i,2]:4d} {V[i,3]:3d} {V[i,4]:02X} | {V[i,8]:4d} {V[i,6]:4d} {V[i,9]:3d}   | {P5[i,8]:4d} {P5[i,6]:4d} {P5[i,9]:3d}   | {P6[i,8]:4d} {P6[i,6]:4d} {P6[i,9]:3d}')
