import math, os
P='/home/claude/cad-54f0/project/'
def w(name,txt): open(P+name+'.part.txt','w').write(txt)
def mesh(a,b,t,phi1=0.0):
    v=180-180.0/b+t*(1+a/b)-phi1*a/b
    return v%(360.0/b)
AX='frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])'
# positions
lay=(-78.75*math.sin(math.radians(11.4)),78.75*math.cos(math.radians(11.4)))
main=(96.45,14.24); out=(150.2,30.8)
cd=math.hypot(out[0]-main[0],out[1]-main[1]); tmo=math.degrees(math.atan2(out[1]-main[1],out[0]-main[0]))
print('lay',lay,'cd',cd,'t',tmo)
t_lay=math.degrees(math.atan2(lay[1],lay[0]))
lay_turn=mesh(25,38,t_lay)
t_main=math.degrees(math.atan2(main[1],main[0])); clutch_turn=mesh(22,56,t_main)
pump=(41.95,-63.6); t_pump=math.degrees(math.atan2(pump[1]-main[1],pump[0]-main[0])); pump_turn=mesh(56,20,t_pump,clutch_turn)
print('lay_turn',lay_turn,'clutch_turn',clutch_turn,'pump_turn',pump_turn)
w('timing_gear','''partdown 2
part "Timing drive gear, 25 teeth" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#8a9098"
  made by machine then heat_treat then grind
  sketch plan on yz { g = gear(25, module: 2.5, arcs: true) - circle(d: 30) }
  gear_body = extrude(plan, 10)
  %s
}
'''%AX)
w('primary_pinion','''partdown 2
part "Primary pinion, 22 teeth" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#8a9098"
  made by machine then heat_treat then grind
  // why: 22 to 56 primary reduction, carried over from the original
  sketch plan on yz { g = gear(22, module: 2.5, arcs: true) - circle(d: 30) }
  gear_body = extrude(plan, 14)
  %s
}
'''%AX)
w('lay_gear','''partdown 2
part "Lay gear, 38 teeth" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#8a9098"
  made by machine then heat_treat then grind
  // why: 25 to 38 here and 19 to 25 on the chains gives the camshafts half crank speed
  sketch plan on yz { g = gear(38, module: 2.5, arcs: true, turn: %.3f deg) - circle(d: 20) - spin(circle(d: 22, center: [30, 0]), count: 6) }
  gear_body = extrude(plan, 10)
  %s
}
'''%(lay_turn,AX))
t_wp=t_lay
wp_turn=mesh(44,22,t_wp)
w('lay_shaft','''partdown 2
part "Timing lay shaft" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#7c838b"
  made by machine then heat_treat then grind
  // Chain sprockets are cut on the shaft, 19 teeth for 6.35 mm pitch chain
  // rough: sprocket tooth form is drawn as gear teeth
  sketch core on yz(-92) { c = circle(d: 14) }
  shaft = extrude(core, 180)
  sketch j_left on yz(60) { c = circle(d: 15) }
  journal_left = extrude(j_left, 12)
  sketch j_right on yz(-92) { c = circle(d: 15) }
  journal_right = extrude(j_right, 10)
  sketch seat on yz(-73) { c = circle(d: 20) }
  gear_seat = extrude(seat, 11)
  sketch sp_r on yz(-81) { s = gear(19, module: 2.0305) }
  sprocket_front = extrude(sp_r, 8)
  sketch sp_l on yz(73) { s = gear(19, module: 2.0305) }
  sprocket_rear = extrude(sp_l, 8)
  // Water pump drive: 44 teeth here, 22 on the pump, so the pump turns at crank speed
  sketch wp on yz(83) { s = gear(44, module: 1) }
  pump_drive = extrude(wp, 5)
  %s
}
'''%AX)
w('cam_sprocket','''partdown 2
part "Cam sprocket, 25 teeth" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#8a9098"
  made by machine then heat_treat
  // rough: sprocket tooth form is drawn as gear teeth
  sketch plan on yz { s = gear(25, module: 2.0268) - circle(d: 18) - spin(circle(d: 9, center: [16, 0]), count: 5) }
  sprocket = extrude(plan, 8)
  %s
}
'''%AX)
L=194.89
w('cam_chain','''partdown 2
part "Cam chain" {
  material "Steel" (density: 7850 kg/m3)
  color "#3a3d42"
  bought
  designation "Cam chain, 6.35 mm pitch, about 84 links"
  param span: length = %.2f in 150..240 "Sprocket centre distance"
  // rough: drawn as a band; guides and tensioner are not drawn
  sketch plan on xy {
    band = slot(from: [0, 0], to: [span, 0], width: 44.2, end_width: 56.3) - slot(from: [0, 0], to: [span, 0], width: 33, end_width: 45.1)
  }
  chain = extrude(plan, 7, both: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''%L)
# rocker and top end, in head coordinates
w('rocker','''partdown 2
part "Exhaust rocker" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#6f757d"
  made by cast then machine then heat_treat as "Investment casting"
  // why: one camshaft works the inlet buckets directly; this forked rocker carries its lift across to both exhaust valves
  // Drawn in the head's own axes
  sketch arm_plan on yz(10.5) {
    arm = circle(r: 9.5, center: [2, 111]) + slot(from: [2, 111], to: [33.5, 88], width: 11) + circle(r: 5, center: [36.9, 85.5]) + slot(from: [2, 111], to: [-15, 113], width: 9)
  }
  arm_a = extrude(arm_plan, 11)
  arm_b = mirror(arm_a, across: yz)
  sketch bridge_plan on xy(108.5) { bridge = rect(43, 5.5, center: [0, -15.25]) }
  bridge = extrude(bridge_plan, 9)
  sketch spar_plan on yz(-5) { spar = slot(from: [-14, 115.5], to: [-42.23, 118.65], width: 6) + circle(r: 6, center: [-42.23, 118.65]) }
  spar = extrude(spar_plan, 10)
  pin_bore = cut(along: [[-23, 2, 111], [23, 2, 111]], d: 12.02)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('rocker_pin','''partdown 2
part "Rocker pin" {
  material "Case-hardened steel" (density: 7850 kg/m3)
  color "#2f3237"
  made by turn then heat_treat then grind
  param side: count = 1 in -1..1 "1 or -1: which side of the plug well"
  sketch plan on yz(side * 21.75) { pin = circle(d: 12, center: [2, 111]) }
  pin = extrude(plan, 23, both: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('cam_cap','''partdown 2
part "Cam cap and rocker post" {
  material "6061-T6"
  color "#aeb2b7"
  made by machine
  param side: count = 1 in -1..1 "1 or -1"
  param top: length = 98.65 in 90..110 "Head top face"
  // why: line-bored with the head; also carries the rocker pin
  // rough: the two M6 screws are not drawn
  sketch plan on yz(side * 28) { block = rect(70, 23, center: [-23, top + 11.5], corner: 3) }
  cap = extrude(plan, 10, both: true)
  cam_bore = cut(along: [[-40, -42.2351, top], [40, -42.2351, top]], d: 24.02)
  pin_bore = cut(along: [[-40, 2, 111], [40, 2, 111]], d: 12)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('valve_cover','''partdown 2
part "Valve cover" {
  material "AZ91 magnesium" (density: 1810 kg/m3)
  color "#6d7279"
  made by cast then machine then coat as "Die casting"
  param top: length = 98.65 in 90..110 "Head top face"
  param height: length = 38 in 30..45 "Height"
  sketch plan on xy(top) {
    outline = rect(116, 120, center: [0, -4], corner: 10) + rect(24, 69, center: [66.3, -44.5], corner: 4)
  }
  lid = extrude(plan, height)
  crown = fillet(edges(lid.end, lid.sides), 6)
  hollow = shell(open: lid.start, wall: 3)
  frame plug_top = place(origin: [0, 0, top + height], z: [0, 0, 1], x: [1, 0, 0])
  plug_hole = hole(plug_top, at: [0, 0], d: 24)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('spark_plug','''partdown 2
part "Spark plug" {
  material "Steel" (density: 7850 kg/m3)
  color "#d8d8d4"
  bought
  designation "NGK CR8EB"
  sketch half on xz { profile = polygon([[0, -17], [4.9, -17], [4.9, 0], [8, 0], [8, 12], [5, 14], [5, 40], [3, 44], [0, 44]]) }
  plug = revolve(half, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('throttle_body','''partdown 2
part "Throttle body" {
  material "A380 aluminium" (density: 2700 kg/m3)
  color "#9a9ea4"
  bought
  designation "Throttle body, {bore} mm, with injector and position sensor"
  param bore: length = 38 in 36..42 "Throttle bore"
  sketch plan on xy(4) { body = circle(d: bore + 10) - circle(d: bore) }
  body = extrude(plan, 66)
  spindle = tube(along: [[-34, 0, 38], [34, 0, 38]], d: 9)
  injector = tube(along: [[0, -18, 26], [0, -44, 52]], d: 16)
  bore_again = cut(along: [[0, 0, 3], [0, 0, 71]], d: bore)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('stud','''partdown 2
part "Head stud" {
  material "4340 steel" (density: 7850 kg/m3)
  color "#3d4147"
  bought
  designation "Stud M10 x 1.25 x {length}, waisted, with flanged nut"
  param length: length = 128 in 100..150 "Length"
  sketch half on xz { profile = polygon([[0, -22], [5, -22], [5, 0], [4.2, 2], [4.2, length - 46], [5, length - 44], [5, length - 34], [10, length - 34], [10, length - 32], [7.5, length - 24], [5, length - 24], [5, length - 22], [0, length - 22]]) }
  stud = revolve(half, axis: y)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
# gearbox
teeth=[(12,31),(13,25),(15,23),(19,24),(21,22)]; xs=[30,16,2,-12,-26]
def gears(which):
    s=''
    for i,((a,b),x) in enumerate(zip(teeth,xs)):
        m=2*cd/(a+b)
        if which=='main':
            s+='  sketch g%d_plan on yz(%.1f) { g = gear(%d, module: %.4f, arcs: true) }\n  gear_%d = extrude(g%d_plan, 11)\n'%(i+1,x-5.5,a,m,i+1,i+1)
        else:
            s+='  sketch g%d_plan on yz(%.1f) { g = gear(%d, module: %.4f, arcs: true, turn: %.3f deg) }\n  gear_%d = extrude(g%d_plan, 11)\n'%(i+1,x-5.5,b,m,mesh(a,b,tmo),i+1,i+1)
    return s
w('mainshaft','''partdown 2
part "Gearbox mainshaft" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#858b93"
  made by machine then heat_treat then grind
  // why: the original five-speed set is carried over; tooth counts are the manual's RXV figures (12, 13, 15, 19, 21)
  // rough: gears are drawn fixed to the shaft, with no dogs, bushes or selector grooves
  sketch core on yz(-38) { c = circle(d: 20) }
  shaft = extrude(core, 76)
  sketch right on yz(-135) { c = circle(d: 25) }
  right_end = extrude(right, 97)
  sketch left on yz(38) { c = circle(d: 17) }
  left_end = extrude(left, 14)
%s  %s
}
'''%(gears('main'),AX))
w('output_shaft','''partdown 2
part "Gearbox output shaft" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#858b93"
  made by machine then heat_treat then grind
  // Tooth counts are the manual's RXV figures (31, 25, 23, 24, 22). The end stands 115.4 from the centre plane, as measured on the scan
  // rough: gears are drawn fixed to the shaft
  sketch core on yz(-38) { c = circle(d: 24) }
  shaft = extrude(core, 76)
  sketch right on yz(-52) { c = circle(d: 17) }
  right_end = extrude(right, 14)
  sketch left on yz(38) { c = circle(d: 25) }
  left_end = extrude(left, 77.4)
%s  %s
}
'''%(gears('out'),AX))
w('output_sprocket','''partdown 2
part "Output sprocket, 15 teeth" {
  material "Steel" (density: 7850 kg/m3)
  color "#3f4349"
  bought
  designation "Front sprocket, 520 chain, 15 teeth, 25 mm spline"
  param chain_line: length = 97 in 60..110 "PLACEHOLDER: sprocket centre from the centre plane, to measure on the bike"
  // rough: tooth form is drawn as gear teeth
  sketch plan on yz(chain_line - 3.5) { s = gear(15, module: 5.09) - circle(d: 25) }
  sprocket = extrude(plan, 7)
  %s
}
'''%AX)
w('shift_drum','''partdown 2
part "Selector drum and shaft (stand-in)" {
  material "Steel" (density: 7850 kg/m3)
  color "#70767e"
  bought
  designation "Original selector drum, forks and shaft, carried over"
  // rough: a stand-in for the original selector parts; only the shaft end is at its measured place
  sketch drum_plan on yz(-34) { d = circle(d: 40, center: [128, -36]) }
  drum = extrude(drum_plan, 68)
  sketch shaft_plan on yz(-34) { s = circle(d: 12.5, center: [190.3, -33.4]) }
  shaft = extrude(shaft_plan, 109.7)
  sketch link_plan on yz(20) { l = slot(from: [128, -36], to: [190.3, -33.4], width: 10) }
  link = extrude(link_plan, 5)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('clutch_basket','''partdown 2
part "Clutch basket with primary gear, 56 teeth" {
  material "A380 aluminium" (density: 2700 kg/m3)
  color "#a9adb3"
  made by cast then turn then mill as "Die casting"
  // why: a cup turned from a casting, with the finger slots milled; the steel gear ring is riveted on in the real part
  sketch gear_plan on yz(-87) { g = gear(56, module: 2.5, arcs: true, turn: %.3f deg) - circle(d: 32) }
  primary_gear = extrude(gear_plan, 14)
  sketch back_plan on yz(-91) { b = circle(d: 134) - circle(d: 32) }
  back = extrude(back_plan, 4)
  sketch wall_plan on yz(-133) { wall = circle(d: 134) - circle(d: 126) - spin(rect(12, 10, center: [65, 0]), count: 12) }
  fingers = extrude(wall_plan, 42)
  %s
}
'''%(clutch_turn,AX))
w('clutch_hub','''partdown 2
part "Clutch hub" {
  material "7075-T6"
  color "#9da2a8"
  made by machine then coat
  sketch plan on yz(-131) { hub = circle(d: 96) - circle(d: 25) }
  hub = extrude(plan, 38)
  sketch relief on yz(-131) { r = circle(d: 82) - circle(d: 44) }
  lighten = cut(relief, depth: -30)
  %s
}
'''%AX)
w('clutch_pack','''partdown 2
part "Clutch plates" {
  material "Steel and friction plates" (density: 4500 kg/m3)
  color "#5b4a3a"
  bought
  designation "Clutch pack: 8 friction 2.75, 2 steel 1.5, 5 steel 2.0"
  sketch plan on yz(-130) { ring = circle(d: 124) - circle(d: 98) }
  pack = extrude(plan, 35)
  %s
}
'''%AX)
w('pressure_plate','''partdown 2
part "Clutch pressure plate" {
  material "7075-T6"
  color "#9da2a8"
  made by machine then coat
  // rough: the six springs and their screws are not drawn
  sketch plan on yz(-137) { plate = circle(d: 122) - circle(d: 30) }
  plate = extrude(plan, 6)
  sketch posts on yz(-142) { p = spin(circle(d: 15, center: [36, 0]), count: 6) }
  spring_posts = extrude(posts, 5)
  %s
}
'''%AX)
w('bearing','''partdown 2
part "Ball bearing" {
  material "Bearing steel" (density: 7800 kg/m3)
  color "#c8ccd1"
  bought
  designation "Deep-groove ball bearing {bore} x {outer} x {width}"
  param bore: length = 25 in 10..40 "Bore"
  param outer: length = 52 in 20..80 "Outside diameter"
  param width: length = 15 in 6..20 "Width"
  sketch plan on xy { ring = circle(d: outer) - circle(d: bore + 0.02) }
  bearing = extrude(plan, width, both: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
# starter train
import math
tdir=math.degrees(math.atan2(-33.6,-121.4))%360
t_a=mesh(53,11,tdir); t_b=mesh(60,42,tdir,0.0); t_s=mesh(42,12,tdir,t_b)
print('starter',tdir,t_a,t_b,t_s)
w('sprag_gear','''partdown 2
part "Starter gear with one-way clutch, 53 teeth" {
  material "8620 steel" (density: 7850 kg/m3)
  color "#8a9098"
  bought
  designation "Starter driven gear and sprag clutch, 53 teeth, module 1.5"
  sketch plan on yz { g = gear(53, module: 1.5) - circle(d: 30.1) }
  gear_body = extrude(plan, 12)
  %s
}
'''%AX)
w('starter_idler_a','''partdown 2
part "Starter idler, 60 and 11 teeth" {
  material "Steel" (density: 7850 kg/m3)
  color "#8a9098"
  bought
  designation "Starter double idler, 60 teeth module 1 with 11 teeth module 1.5"
  sketch small on yz { g = gear(11, module: 1.5, turn: %.3f deg) }
  small_gear = extrude(small, 12)
  sketch big on yz(12) { g = gear(60, module: 1) }
  big_gear = extrude(big, 6)
  %s
}
'''%(t_a,AX))
w('starter_idler_b','''partdown 2
part "Starter idler, 42 teeth" {
  material "Steel" (density: 7850 kg/m3)
  color "#8a9098"
  bought
  designation "Starter idler, 42 teeth module 1"
  sketch plan on yz(12) { g = gear(42, module: 1, turn: %.3f deg) }
  gear_body = extrude(plan, 6)
  %s
}
'''%(t_b,AX))
w('starter','''partdown 2
part "Starter motor" {
  material "Starter motor" (density: 4200 kg/m3)
  color "#2d3035"
  bought
  designation "Starter motor, 12 V, about 0.6 kW, 12-tooth module 1 pinion"
  // why: a little more power than the original 480 W unit, and 24 to 1 reduction, to turn 12 to 1 compression without a decompressor
  sketch body on yz(-30) { b = circle(d: 54) }
  motor = extrude(body, 88)
  sketch nose on yz(58) { n = circle(d: 26) }
  nose = extrude(nose, 14)
  sketch pinion on yz(72) { g = gear(12, module: 1, turn: %.3f deg) }
  pinion = extrude(pinion, 6)
  %s
}
'''%(t_s,AX))
w('rotor','''partdown 2
part "Alternator rotor" {
  material "Steel with magnets" (density: 7300 kg/m3)
  color "#44484e"
  bought
  designation "Permanent-magnet flywheel rotor, 350 W class, taper bore"
  // why: the flywheel mass sets how fast the engine gains and loses speed; kept small here
  sketch half on xy { profile = polygon([[0, 12], [6, 12], [6, 50], [38, 50], [38, 56], [0, 56], [0, 22]]) }
  rotor = revolve(half, axis: x)
  %s
}
'''%AX)
w('stator','''partdown 2
part "Alternator stator" {
  material "Copper and iron" (density: 6500 kg/m3)
  color "#b06a2c"
  bought
  designation "Stator, 12 V 350 W"
  sketch plan on yz(10) { s = circle(d: 94) - circle(d: 40) }
  stator = extrude(plan, 24)
  %s
}
'''%AX)
w('oil_pump','''partdown 2
part "Oil pump, feed and scavenge" {
  material "Aluminium and steel" (density: 4000 kg/m3)
  color "#8f6f3a"
  bought
  designation "Twin gerotor pump: feed and scavenge rotors on one shaft, 20-tooth drive gear"
  // why: dry sump kept; the pump sits in the right case wall and is driven from the clutch gear
  sketch body on yz(-59.5) { b = circle(d: 46) }
  housing = extrude(body, 20)
  sketch shaft on yz(-88) { s = circle(d: 10) }
  shaft = extrude(shaft, 30)
  sketch drive on yz(-87) { g = gear(20, module: 2.5, turn: %.3f deg) - circle(d: 9) }
  drive_gear = extrude(drive, 14)
  %s
}
'''%(pump_turn,AX))
w('oil_filter','''partdown 2
part "Oil filter and cover" {
  material "6061-T6"
  color "#6d7279"
  made by turn then mill
  // why: a full-flow paper cartridge on the pressure gallery, reached from the front without draining the tank
  // rough: the ports through its mounting face are not drawn
  sketch plan on xy { cup = circle(d: 54) }
  cup = extrude(plan, 52)
  rim = chamfer(edges(cup.end, cup.sides), 4)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('oil_union','''partdown 2
part "Oil line union" {
  material "Steel" (density: 7850 kg/m3)
  color "#c9a23a"
  bought
  designation "Banjo bolt M12 x 1.5 with banjo and two 12 x 18 x 1.5 washers"
  sketch half on xz { profile = polygon([[0, 0], [11, 0], [11, 12], [8.5, 12], [8.5, 18], [0, 18]]) }
  banjo = revolve(half, axis: y)
  hose_tail = tube(along: [[0, 0, 6], [0, -26, 6]], d: 11)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w('water_pump','''partdown 2
part "Water pump" {
  material "A380 aluminium" (density: 2700 kg/m3)
  color "#8d9197"
  made by cast then machine as "Die casting"
  // why: centrifugal pump at crank speed off the lay shaft; outlets face the two barrel spigots across the valley
  // rough: impeller and seal are not drawn
  sketch gear_plan on yz(83) { g = gear(22, module: 1, turn: %.3f deg) }
  pump_gear = extrude(gear_plan, 5)
  sketch shaft_plan on yz(83) { s = circle(d: 10) }
  shaft = extrude(shaft_plan, 30)
  sketch body_plan on yz(97) { b = circle(d: 58) }
  volute = extrude(body_plan, 22)
  inlet = tube(along: [[119, 0, 0], [137, 0, 0]], d: 20)
  outlet_front = tube(along: [[108, 0, 24], [108, -22, 44]], d: 16)
  outlet_rear = tube(along: [[108, 0, 24], [108, 26, 40]], d: 16)
  %s
}
'''%(wp_turn,AX))
w('mount_spacer','''partdown 2
part "Upper mount spacer" {
  material "4130 steel" (density: 7850 kg/m3)
  color "#565b62"
  made by saw then turn
  // why: carries the clamp load of the 202 mm frame bolt between the two lugs
  sketch plan on yz { t = circle(d: 18) - circle(d: 10.6) }
  tube_body = extrude(plan, 136, both: true)
  %s
}
'''%AX)
print('written')
