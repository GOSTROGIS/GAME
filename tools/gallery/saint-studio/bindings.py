"""Bind secondary tools to the hand holding them in a two-handed presentation."""
def hand_for(name,x,page_y):
    if kind=='lenses' and name in ['Hand-ground glass','Implement · ferrule'] and page_y>uy-15:
        return 'hand.L'
    if kind=='shears' and name.startswith('Patient shroud'):
        return 'hand.L'
    if kind=='wheel' and (name.startswith(('Lantern ·','Side lantern')) or name=='Implement · chased shaft' and x>200):
        return 'hand.L'
    if kind=='book' and (name=='Writing quill' or name=='Implement · chased shaft' and x<145):
        return 'hand.R'
    if kind=='weathervane' and x>170 and name in ('Implement · document','Implement · chased shaft'):
        return 'hand.L'
    if kind=='ladle' and page_y<85:
        return 'hand.L'
    if kind=='spindle' and name=='Implement · chased shaft' and x>169:
        return 'hand.L'
    return 'implement'
for (name,material),(vs,fs,uv,weights) in parts.items():
    for i,(x,y,z) in enumerate(vs):
        if weights[i]=='implement':
            weights[i]=hand_for(name,150+x/scale,300-z/scale)
