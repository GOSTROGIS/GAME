"""Sloped diamond disc and radial cartilage built from the Basin Skate portrait."""
def skate_disc():
    """Paired closed pectoral volumes with rounded free margins, vaulted above the wash water."""
    ribbonpoints=[
        [(59,36,-3),(58,30,1),(49,27,2),(39,25,4),(30,24,4),(23,26,3),(18,29,1),(25,31,-.8),(36,34,-2.2),(44,36,-3.5),(51,39,-4),(59,40,-4.7)],
        [(58,31,1),(60,29,2),(66,30.2,3.5),(74,32.8,4.5),(83,37,6),(88,41,5),(79,39.5,3.5),(72,39,2),(66,38.4,0),(62,40,-3),(59,40,-4)]]
    for j,outline in enumerate(ribbonpoints):
        s=1 if j else -1
        root=(58,34,-.5);wing=joint('Pectoral'+str(s),root,end=(74 if j else 31,35,s*4))
        center=(68,34,1.9) if j else (40,30,1)
        # X and Y follow the painting. Depth changes by fin and through each
        # cross-section so the underside and leading margin remain distinct.
        pts=[lerp_rows(outline,i/4).tolist() for i in range(4*(len(outline)-1)+1)]
        ctr=(center[0],center[1],center[2]-1.2)
        folded_shell(root,pts,ctr,'nacre',wing)
        for i in range(7,len(pts)-7,4):
            tip=pts[i];q=tuple((a+b)/2 for a,b in zip(root,tip))
            wire([root,(q[0],q[1],q[2]-.33),tuple(tip)],.13,'brocade',wing)
    spine=[(29,16,9),(30,21,8),(37,24,7),(44,25,5),(50,27,3),(55,30,1),(58,33,-1),(61,37,-4),(63,40,-6)]
    controls=curving('Swim spine',spine,[.10,.39,.58,.79,1.12,1.9,3.05,3.0,.48],'nacre')
    for j,s in enumerate([-1,1]):
        h=controls[-2];bead(58+s*2.1,32+s*.55,-2.6,1.02,.68,.66,'brocade',h)
        eye(58+s*2.25,32.2+s*.55,-3.15,.55,h)
        for ix in range(5):
            xx=55+s*(2.5+ix*.65)
            wire([(xx,32+ix*.47,.8),(xx+1,33+ix*.5,.2),(xx+1.2,33.4+ix*.5,-.5)],.13,'dark',h)
    return ['The skate’s sloping diamond disc follows the two paddle contours in the portrait, with separate convex upper surfaces and curved margins.','The tapering whip, paired raised eyes, gill slits and cartilage spokes follow the swimming body.']
design['ray']=skate_disc
