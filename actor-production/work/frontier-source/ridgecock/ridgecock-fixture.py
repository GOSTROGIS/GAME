c=point(.675,.102,.515);pivot(c);base=point(.675,.218,.515);top=c+[0,0,.061*unit];tube('Socket anchored in tail',[base,c-[0,0,.02*unit],c],[.015,.009,.012],iron,parentBone)
tube('Copper bearing spindle',[c-[0,0,.018*unit],c,top,top+[0,0,.019*unit]],[.010,.016,.008,.0009],gold,k)
def vanePoint(x,y):return point(x,y,.515)
a=vanePoint(.501,.115);b=vanePoint(.904,.086)
tube('Continuous copper arrow shaft',[a,c,b],[.0068,.0085,.0061],gold,k)
head=[vanePoint(x,y) for x,y in [(.48,.118),(.544,.082),(.536,.106),(.548,.124),(.534,.142)]];plate('Forged direction arrowhead',head,bright)
for i in range(2):
 poly=[vanePoint(x+.041*i,y-.002*i) for x,y in [(.791,.091),(.826,.049),(.866,.046),(.843,.086),(.867,.123),(.827,.122)]];plate('Split vane fletching '+str(i),poly,iron if i else gold)
tube('Bearing collar',[c-[0,0,.009*unit],c+[0,0,.009*unit]],[.018,.018],bright,k)
