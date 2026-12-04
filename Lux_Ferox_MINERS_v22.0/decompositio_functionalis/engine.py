"""Lot 169: three fixed fictional ventilation assemblies; no design generator."""
FUNCTIONS=('housing','air','control')
# block: (functions, mass kg, baseline replacement EUR, upgrade EUR, downtime h)
BLOCKS={
 'whole':(FUNCTIONS,10,600,660,100),
 'housing':(('housing',),8,440,440,100),
 'cartridge':(('air','control'),2,160,220,50),
 'drive':(('air',),1.5,120,150,35),
 'controller':(('control',),.5,60,90,25),
}
ARCHITECTURES={'integral':('whole',),'cartridge':('housing','cartridge'),'split':('housing','drive','controller')}

def decomposition(architecture):
    blocks=ARCHITECTURES[architecture]
    coverage={f:[b for b in blocks if f in BLOCKS[b][0]] for f in FUNCTIONS}
    assert all(len(v)==1 for v in coverage.values())
    return {'architecture':architecture,'blocks':list(blocks),'coverage':coverage,'mass_kg':sum(BLOCKS[b][1] for b in blocks),'initial_cost_eur':sum(BLOCKS[b][2] for b in blocks),'internal_boundaries':len(blocks)-1}

def run():
    return {'schema':'decompositio169.v1','scope':'Fixed abstract civil ventilation assemblies; interface boundaries are counts, not electrical designs.','rows':[decomposition(a) for a in ARCHITECTURES]}
