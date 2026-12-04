// Concept geometry only; units mm. No fabrication approval.
L=1000;
T=150;
F=0.5;
color("steelblue") cube([L,L,T*F]);
color("orange") translate([0,0,T*F]) cube([L,L,T*(1-F)]);
