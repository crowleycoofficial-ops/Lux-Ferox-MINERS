"""Lot 203: separate electricity and useful heat balances; synthetic temperatures."""
from circulatio_materiae.engine import nonnegative

def heat_balance(process_wh, demand_heat_wh, source_c, sink_c, reuse):
    nonnegative(process_wh,demand_heat_wh,source_c,sink_c)
    if type(reuse) is not bool: raise ValueError('invalid recovery flag')
    source=process_wh*3//5 # fraction of electrical process input, not additional energy
    eligible=source_c>=sink_c+10
    delivered=min(demand_heat_wh,source*4//5) if reuse and eligible else 0
    extracted=(delivered*5+3)//4
    pump=(delivered+9)//10
    return dict(process_wh=process_wh,heat_demand_wh=demand_heat_wh,source_heat_wh=source,source_c=source_c,sink_c=sink_c,eligible=eligible,extracted_wh=extracted,delivered_wh=delivered,transfer_loss_wh=extracted-delivered,unrecovered_source_wh=source-extracted,external_heat_wh=demand_heat_wh-delivered,aux_electricity_wh=pump)
