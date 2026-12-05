"""Conservative, explicit conversions; no interpretation of unstructured text."""
from decimal import Decimal, localcontext, InvalidOperation
import re

# dimension, target, multiplier, additive offset (in target unit)
UNITS={}
def family(dim,target,items):
    for unit,scale,offset in items:
        UNITS[unit]=(dim,target,Decimal(scale),Decimal(offset))
family('length','m',[(u,s,'0') for u,s in [('m','1'),('cm','.01'),('mm','.001'),('µm','.000001'),('μm','.000001'),('nm','.000000001'),('km','1000')]])
family('mass','kg',[(u,s,'0') for u,s in [('kg','1'),('g','.001'),('mg','.000001'),('t','1000')]])
family('time','s',[(u,s,'0') for u,s in [('s','1'),('ms','.001'),('min','60'),('h','3600')]])
family('power','W',[(u,s,'0') for u,s in [('W','1'),('mW','.001'),('kW','1000'),('MW','1000000')]])
family('energy','J',[(u,s,'0') for u,s in [('J','1'),('kJ','1000'),('MJ','1000000'),('Wh','3600'),('kWh','3600000')]])
family('pressure','Pa',[(u,s,'0') for u,s in [('Pa','1'),('kPa','1000'),('MPa','1000000'),('GPa','1000000000'),('bar','100000')]])
family('force','N',[(u,s,'0') for u,s in [('N','1'),('kN','1000'),('mN','.001')]])
family('frequency','Hz',[(u,s,'0') for u,s in [('Hz','1'),('kHz','1000'),('MHz','1000000'),('GHz','1000000000')]])
family('temperature','K',[('K','1','0'),('°C','1','273.15')])
family('temperature_difference','K',[('Δ°C','1','0'),('ΔK','1','0')])
family('ratio','1',[('1','1','0'),('%','.01','0')])
family('voltage','V',[('V','1','0'),('mV','.001','0'),('kV','1000','0')])
family('current','A',[('A','1','0'),('mA','.001','0'),('µA','.000001','0'),('μA','.000001','0')])
family('speed','m/s',[('m/s','1','0'),('cm/s','.01','0'),('mm/s','.001','0')])
family('density','kg/m³',[('kg/m³','1','0'),('kg/m3','1','0'),('g/cm³','1000','0'),('g/cm3','1000','0')])
NUM=re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?\Z')
def normalize(m):
    out={'original':m,'state':'UNRESOLVED'}
    unit=m['unit'].strip(); value=str(m['value']).strip()
    if unit not in UNITS: return dict(out,reason='UNSUPPORTED_OR_AMBIGUOUS_UNIT')
    if len(value)>80 or not NUM.fullmatch(value): return dict(out,reason='NON_SCALAR_OR_AMBIGUOUS_VALUE')
    dim,target,factor,offset=UNITS[unit]
    # Absolute vs differential temperature cannot be inferred merely from °C or K.
    if dim=='temperature' and not re.search(r'\b(?:absolute|absolue|absolu)\b',m['quantity'],re.I):
        return dict(out,reason='TEMPERATURE_KIND_UNSPECIFIED')
    try:
        with localcontext() as ctx:
            ctx.prec=300
            x=Decimal(value)
            if not x.is_finite() or abs(x.adjusted())>100: return dict(out,reason='VALUE_OUT_OF_BOUND')
            v=x*factor+offset
            if dim=='temperature' and v<0: return dict(out,reason='NEGATIVE_ABSOLUTE_TEMPERATURE')
            # Canonical decimal text, never binary float arithmetic.
            val=format(v,'f'); val=val.rstrip('0').rstrip('.') if '.' in val else val
            if v==0: val='0'
    except (InvalidOperation,ValueError): return dict(out,reason='INVALID_NUMBER')
    return dict(out,state='NORMALIZED',dimension=dim,unit=target,value=val)
