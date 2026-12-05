"""Lot 202: synthetic same-grade recovery; integer grams and Wh."""
def nonnegative(*xs):
    if any(type(x) is not int or x < 0 for x in xs): raise ValueError('nonnegative integers required')

def balance(pending_g, gross_g, net_g, recover, qualified):
    nonnegative(pending_g,gross_g,net_g)
    if net_g>gross_g or type(recover) is not bool or type(qualified) is not bool: raise ValueError('invalid material inputs')
    if recover and not qualified: raise ValueError('recovery qualification absent')
    # Process only older residues, up to 1000 g input; no unused recovered material generated.
    feed=min(pending_g,1000,(gross_g*5+3)//4) if recover else 0
    recovered=feed*4//5
    assert recovered<=gross_g
    rejected=feed-recovered
    virgin=gross_g-recovered
    fresh=gross_g-net_g
    pending_end=pending_g-feed+fresh
    return dict(pending_start_g=pending_g,feed_g=feed,recovered_g=recovered,virgin_g=virgin,net_g=net_g,fresh_residue_g=fresh,recovery_reject_g=rejected,pending_end_g=pending_end,recovery_wh=(feed+19)//20,recovery_cost_cents=feed//2)
