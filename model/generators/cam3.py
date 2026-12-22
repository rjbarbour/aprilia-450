import numpy as np
def three_arc(rb,L,beta_deg,rn):
    b=np.radians(beta_deg); c=rb+L-rn
    A=(c*c-(rb-rn)**2)/(2*((rb-rn)-c*np.cos(b))); R=rb+A
    N=np.array([c,0.0])
    F2=np.array([-A*np.cos(b),-A*np.sin(b)]); F1=np.array([-A*np.cos(b),A*np.sin(b)])
    T1=rb*np.array([np.cos(b),-np.sin(b)]); T2=rb*np.array([np.cos(b),np.sin(b)])
    Q1=N+rn*(N-F1)/np.linalg.norm(N-F1); Q2=N+rn*(N-F2)/np.linalg.norm(N-F2)
    tht=np.degrees(np.arctan2((N-F2)[1],(N-F2)[0])); v=c*np.sin(np.radians(tht))
    psi1=np.degrees(np.arccos(1-1/A))
    return dict(R=R,A=A,T1=T1,T2=T2,Q1=Q1,Q2=Q2,v=v,dur1=2*(beta_deg-psi1),tht=tht)
out={}
for nm,L in (('inlet',7.5),('exhaust',7.2)):
    d=three_arc(14.0,L,70.0,2.5); out[nm]=d
    print(nm,{k:(np.round(x,3).tolist() if hasattr(x,'tolist') else round(float(x),3)) for k,x in d.items()})
def shape(d,rb=14.0,rn=2.5):
    f=lambda p:'[%.4f, %.4f]'%(p[0],p[1])
    return 'path(%s, arc(%s, radius: %.4f, way: ccw), arc(%s, radius: %.4f, way: ccw), arc(%s, radius: %.4f, way: ccw), arc(%s, through: [%.4f, 0]))'%(f(d['T1']),f(d['Q1']),d['R'],f(d['Q2']),rn,f(d['T2']),d['R'],f(d['T1']),-rb)
txt='''partdown 2
part "Camshaft" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#7c838b"
  made by machine then heat_treat then grind
  or made by cast then grind, material "Chilled cast iron" (density: 7200 kg/m3)

  param hand: count = 1 in -1..1 "1 front head, -1 rear head (mirrored timing)"
  param centre: angle = 48 in 40..56 "Lobe centre from top dead centre, cam degrees"
  // why: three-arc lobes, base radius 14, flank radius %.1f, nose radius 2.5.
  // Inlet lift 7.5 on a flat 26 mm bucket: the contact point moves %.1f mm off centre, inside the 13 mm bucket radius.
  // Open period is 140 cam degrees seat to seat and about %.0f at 1 mm lift.
  // rough: no clearance ramps; the exhaust lobe is drawn with the same construction although it runs on a curved rocker pad
  let inlet_shape = formula(k, is: %s)
  let exhaust_shape = formula(k, is: %s)
  // Angles are from +Y toward +Z about the shaft, at overlap top dead centre
  let inlet_at = -74 deg - hand * centre
  let exhaust_at = 90 deg + hand * centre

  sketch shaft_plan on yz(-35) { shaft = circle(d: 20) }
  shaft = extrude(shaft_plan, 68)
  sketch journal_plan on yz(-33) { journal = circle(d: 24) }
  journal_far = extrude(journal_plan, 10)
  sketch journal2_plan on yz(23) { journal = circle(d: 24) }
  journal_near = extrude(journal2_plan, 10)
  sketch drive_plan on yz(33) { stub = circle(d: 18) }
  drive_stub = extrude(drive_plan, 39)
  sketch in_a_plan on yz(10.5) { lobe = turn(inlet_shape(1), inlet_at) }
  inlet_lobe_a = extrude(in_a_plan, 12)
  sketch in_b_plan on yz(-22.5) { lobe = turn(inlet_shape(1), inlet_at) }
  inlet_lobe_b = extrude(in_b_plan, 12)
  sketch ex_plan on yz(-5) { lobe = turn(exhaust_shape(1), exhaust_at) }
  exhaust_lobe = extrude(ex_plan, 10)
  oil_bore = cut(along: [[-36, 0, 0], [73, 0, 0]], d: 9)

  frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame sprocket_seat = place(origin: [62.8, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
'''%(out['inlet']['R'],out['inlet']['v'],out['inlet']['dur1'],shape(out['inlet']),shape(out['exhaust']))
open('/home/claude/cad-54f0/project/camshaft.part.txt','w').write(txt)
