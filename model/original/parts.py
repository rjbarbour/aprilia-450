"""Every part of the original engine, as Partdown templates.

$...$ holds an expression. Its names are dimensions from dimensions.csv; nothing else defines a size that has a
source. A bare number in a template is a drawing choice (assumed). Sketches on yz have Y across and Z up.
"""
STEEL = 'material "Steel" (density: 0.00785 g/mm3)'
CASE = 'material "AlSi9Cu3 die-cast" (density: 0.00275 g/mm3)'
BASE = 'frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])'
AXIS = 'frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])'
PARTS = {}


def part(key, name, color, material, body, made='made by machine', params=''):
    PARTS[key] = (name, color, material, body, made, params)


# ---------------------------------------------------------------- crank train
part('crank', 'Crankshaft', '#8f959c', STEEL, '''
  // One piece, on plain main bearings (documented). The crankpin is straight up at 0 degrees
  let throw = $stroke / 2$
  sketch right_half on xy { profile = polygon([[$-crank_r$, 0], [$-crank_r$, $nut_r_d / 2$], [-85, $nut_r_d / 2$], [-85, $crank_nose_d/2$], [-64.6, $crank_nose_d/2$], [-64.6, $main_d / 2$], [$-web_out + 1$, $main_d / 2$], [$-web_out + 1$, 0]]) }
  right_shaft = revolve(right_half, axis: x)
  // rough: the 26 mm seat under the starter gear and the flywheel taper of 1 in 12.5 are assumed; the key is not drawn
  sketch left_half on xy { profile = polygon([[$web_out - 1$, 0], [$web_out - 1$, $main_d / 2$], [63.6, $main_d / 2$], [63.6, $ring_brg_bore/2$], [90, $ring_brg_bore/2$], [90, 12], [118, 9.76], [118, $nut_l_d / 2$], [$crank_l$, $nut_l_d / 2$], [$crank_l$, 0]]) }
  left_shaft = revolve(left_half, axis: x)
  sketch pin_plan on yz($-web_in - 1$) { pin = circle(d: $pin_d$, center: [0, throw]) }
  crankpin = extrude(pin_plan, $2 * web_in + 2$)
  // rough: the web outline is assumed; its faces and the counterweight radius are scaled from the course's section
  let web_shape = formula(k, is: slot(from: [0, 0], to: [0, throw], width: 48, end_width: 46) + (circle(r: $cw_r$) & polygon([[0, 12], [-110, -14], [-110, -90], [110, -90], [110, -14]])))
  sketch web_r_plan on yz($-web_out$) { web = web_shape(1) }
  web_right = extrude(web_r_plan, $web_out - web_in$)
  sketch web_l_plan on yz($web_in$) { web = web_shape(1) }
  web_left = extrude(web_l_plan, $web_out - web_in$)
  // The original feeds its rod bearings through the generator end of the crank (documented)
  feed_nose = cut(along: [[$crank_l + 1$, 0, 0], [30, 0, 0], [10.1, 0, throw]], d: 5, bend: 4)
  pin_oil_a = cut(along: [[-10.1, -20, throw], [-10.1, 20, throw]], d: 4)
  pin_oil_b = cut(along: [[10.1, -20, throw], [10.1, 20, throw]], d: 4)
  pin_link = cut(along: [[-10.1, 0, throw], [10.1, 0, throw]], d: 4)
  frame axis = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame pinion_nut_seat = place(origin: [-92.2, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame flywheel_nut_seat = place(origin: [118.1, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame pin_front = place(origin: [$-rod_w / 2 - 0.1$, 0, throw], z: [1, 0, 0], x: [0, 1, 0])
  frame pin_rear = place(origin: [$rod_w / 2 + 0.1$, 0, throw], z: [1, 0, 0], x: [0, 1, 0])
''', 'made by forge then machine then heat_treat then grind')

part('shell', 'Plain bearing shells', '#c9b27c', 'material "Steel-backed bearing metal" (density: 0.0078 g/mm3)', '''
  // rough: the two half-shells are drawn as one ring, and the oil groove and holes are not drawn
  sketch plan on xy { ring = circle(d: outer - 0.02) - circle(d: inner + 0.06) }
  shell = extrude(plan, width, both: true)
  ''' + BASE, 'bought', '''param inner: length = 38 in 34..40 "Inside diameter"
  param outer: length = 41 in 37..43 "Outside diameter"
  param width: length = 20 in 15..24 "Width"''')

part('rod', 'Connecting rod', '#7d848c', STEEL, '''
  // Split big end with M8x1 cap screws (documented). rough: the outline is assumed inside the measured crank chamber
  let bolt_y = 24.8
  let seat_z = -9
  sketch side on yz {
    blank = round(circle(r: 25.5) + circle(r: 11, center: [0, $rod_len$]) + slot(from: [0, 18], to: [0, $rod_len - 6$], width: 21, end_width: 17), 7) + polygon([[-30, seat_z], [30, seat_z], [30, 14], [-30, 14]], corner: [0.5, 0.5, 4, 4])
  }
  body = extrude(side, $rod_w - 0.1$, both: true)
  big_bore = cut(along: [[-20, 0, 0], [20, 0, 0]], d: $rod_bore$)
  small_bore = cut(along: [[-20, 0, $rod_len$], [20, 0, $rod_len$]], d: $gudgeon_d + 0.03$)
  sketch pocket_plan on yz(11) { pocket = slot(from: [0, 34], to: [0, $rod_len - 20$], width: 11, end_width: 9) }
  pocket = cut(pocket_plan, depth: 7.4)
  pocket_back = mirror(pocket, across: yz)
  frame bolt_a = place(origin: [0, bolt_y, seat_z], z: [0, 0, 1], x: [1, 0, 0])
  frame bolt_b = place(origin: [0, -bolt_y, seat_z], z: [0, 0, 1], x: [1, 0, 0])
  bolt_hole_a = cut(along: [[0, bolt_y, seat_z - 1], [0, bolt_y, 15]], d: $rod_bolt_d + 0.05$)
  bolt_hole_b = cut(along: [[0, -bolt_y, seat_z - 1], [0, -bolt_y, 15]], d: $rod_bolt_d + 0.05$)
  sketch pocket_a_plan on yz { a = polygon([[18.3, seat_z], [40, seat_z], [40, -40], [18.3, -40]], corner: [1, 0, 0, 0]) }
  head_room_a = cut(pocket_a_plan)
  sketch pocket_b_plan on yz { b = polygon([[-18.3, seat_z], [-40, seat_z], [-40, -40], [-18.3, -40]], corner: [1, 0, 0, 0]) }
  head_room_b = cut(pocket_b_plan)
  seam = split(by: xy, half: 1 - piece)
  frame big = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame small = place(origin: [0, 0, $rod_len$], z: [1, 0, 0], x: [0, 1, 0])
  ''' + BASE, 'made by forge then machine', 'param piece: count = 0 in 0..1 "0 rod, 1 cap"')

part('rod_bolt', 'Rod cap screw M$rod_bolt_d$x1', '#3d4147', STEEL, '''
  sketch half on xz { profile = polygon([[0, -5], [5.6, -5], [6, 0], [$rod_bolt_d/2$, 0], [$rod_bolt_d/2$, 23], [0, 23]]) }
  bolt = revolve(half, axis: y)
  ''' + BASE, 'bought')

part('piston', 'Piston', '#c3c6ca', 'material "$piston_alloy$" (density: 0.0027 g/mm3)', '''
  // One compression ring and one oil ring (documented). rough: ring positions, valve pockets and skirt are assumed
  sketch half on xz {
    profile = polygon([[0, $comp_h$], [$bore/2 - 0.03$, $comp_h$], [$bore/2 - 0.03$, $-skirt$], [$bore/2 - 3$, $-skirt$], [$bore/2 - 3$, 6], [$bore/2 - 6$, 9], [$bore/2 - 6$, $comp_h - 8.2$], [0, $comp_h - 8.2$]])
  }
  body = revolve(half, axis: y)
  sketch boss_plan on yz($rod_w/2 + 0.6$) { boss = circle(r: 11) + rect(22, $comp_h - 5$, center: [0, $(comp_h - 5)/2$]) }
  boss_right = extrude(boss_plan, 22)
  boss_left = mirror(boss_right, across: yz)
  // Slipper skirt: the crank webs pass where the sides are cut away
  sketch slipper on xz { side_a = rect(17, 34, center: [34, $-17 + 4$])
    side_b = rect(17, 34, center: [-34, $-17 + 4$]) }
  skirt_cut = cut(slipper)
  sketch grooves on xz { $ring_grooves$ }
  ring_cut = cut(grooves, axis: y)
  pin_bore = cut(along: [[-40, 0, 0], [40, 0, 0]], d: $gudgeon_d + 0.01$)
  frame in_a = place(origin: [$in_x$, $-in_seat_y - 5*sin(in_angle)$, $crown_ref + 5*cos(in_angle)$], z: [0, $-sin(in_angle)$, $cos(in_angle)$], x: [1, 0, 0])
  frame in_b = place(origin: [$-in_x$, $-in_seat_y - 5*sin(in_angle)$, $crown_ref + 5*cos(in_angle)$], z: [0, $-sin(in_angle)$, $cos(in_angle)$], x: [1, 0, 0])
  pocket_in_a = hole(in_a, at: [[0, 0]], d: $in_head_d + 3$, depth: $5 + in_pocket$)
  pocket_in_b = hole(in_b, at: [[0, 0]], d: $in_head_d + 3$, depth: $5 + in_pocket$)
  frame ex_a = place(origin: [$ex_x_v$, $ex_seat_y + 5*sin(ex_angle)$, $crown_ref + 5*cos(ex_angle)$], z: [0, $sin(ex_angle)$, $cos(ex_angle)$], x: [1, 0, 0])
  frame ex_b = place(origin: [$-ex_x_v$, $ex_seat_y + 5*sin(ex_angle)$, $crown_ref + 5*cos(ex_angle)$], z: [0, $sin(ex_angle)$, $cos(ex_angle)$], x: [1, 0, 0])
  pocket_ex_a = hole(ex_a, at: [[0, 0]], d: $ex_head_d + 3$, depth: $5 + ex_pocket$)
  pocket_ex_b = hole(ex_b, at: [[0, 0]], d: $ex_head_d + 3$, depth: $5 + ex_pocket$)
  $dish_cut$
  frame pin = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame slide = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  $ring_frames$
''', 'made by forge then machine then coat')

part('piston_ring', 'Piston ring', '#4a4e54', STEEL, '''
  sketch plan on xy { ring = circle(d: $bore - 0.02$) - circle(d: $bore - 5.6$) }
  ring = extrude(plan, height, both: true)
  ''' + BASE, 'bought', 'param height: length = 0.97 in 0.8..2.5 "Ring height"')

part('gudgeon_pin', 'Piston pin', '#a4a9af', STEEL, '''
  sketch plan on yz(-26) { pin = circle(d: $gudgeon_d$) - circle(d: 9.5) }
  pin = extrude(plan, 52)
  ''' + AXIS, 'bought')

# ---------------------------------------------------------------- cylinders and heads, origin on the case deck, Z up the bore
part('barrel', 'Cylinder barrel', '#aab0b6', 'material "Aluminium, plated bore" (density: 0.0027 g/mm3)', '''
  // Seated in the crankcase and sealed by O-rings (documented). rough: the water space and the wall are assumed
  let low = $liner_step - deck$
  let foot = $liner_bottom - deck$
  sketch half on xz {
    profile = polygon([[$bore/2$, 0], [$liner_flange_d/2$, 0], [$liner_flange_d/2$, -8], [43, -10], [43, -33], [$liner_flange_d/2$, -35], [$liner_flange_d/2$, low], [$liner_spigot_d/2$, low], [$liner_spigot_d/2$, low - 5], [42.4, low - 5], [42.4, low - 8.4], [$liner_spigot_d/2$, low - 8.4], [$liner_spigot_d/2$, low - 21], [41, low - 24], [41, foot], [$bore/2$, foot]])
  }
  barrel = revolve(half, axis: y)
  // Coolant passes through the cut-away edge of the top flange. rough: the number and size of the openings are assumed
  sketch notch_plan on xy { notches = turn(spin(circle(r: 4, center: [$liner_flange_d/2$, 0]), count: 12), 15 deg) }
  notches = cut(notch_plan, depth: 9)
  // why: the two barrels come close together at their lower ends, so the original's skirts are cut away
  sketch relief_plan on xz { a = polygon([[60, foot - 1], [60, foot + 9], [30, foot + 9], [22, foot - 1]])
    b = polygon([[-60, foot - 1], [-60, foot + 9], [-30, foot + 9], [-22, foot - 1]]) }
  skirt_relief = cut(relief_plan)
  ''' + BASE, 'made by cast then machine then coat as "Casting"')

part('o_ring', 'Barrel O-ring 82.22 x 2.62', '#26282b', 'material "FKM" (density: 0.0018 g/mm3)', '''
  // Size documented (parts catalogue). Drawn 0.12 mm thinner than free, to stand for its squeeze
  sketch half on xz { ring = circle(d: 2.5, center: [43.68, 0]) }
  ring = revolve(half, axis: y)
  ''' + BASE, 'bought')

part('head_gasket', 'Head gasket', '#6d7278', STEEL, '''
  sketch plan on xy { g = $head_plan$ - circle(d: $bore + 1.5$) - $bolt_circles(head_bolt_d + 1)$ - polygon([[-56, -78], [-74, -78], [-77, -52], [-75, -11], [-56, -14]], corner: 2) }
  gasket = extrude(plan, $gasket_t$)
  ''' + BASE, 'bought')

part('head', 'Cylinder head', '#b9bdc1', CASE, '''
  // One pattern serves both cylinders, turned about (documented: one head assembly in the parts catalogue)
  // The port faces, camshaft axis, joint height and outline are measured on the scan of a 550. Their heights are lowered by the difference between the two case decks (inferred). rough: everything inside is assumed. Coolant and oil passages are not drawn
  sketch block_plan on xy($gasket_t$) { block = $head_plan$ }
  block = extrude(block_plan, $45 - gasket_t$)
  sketch upper_plan on xy(44) { upper = polygon([[-82, 0], [-82, -84], [45, -76], [62, -70], [62, -4], [33, 0], [33, 60], [-33, 60], [-33, 0]], corner: 6) }
  upper = extrude(upper_plan, $joint_z - 44$)
  sketch well_plan on xy($joint_z$) { well = polygon([[-79, -3], [-79, -80], [42, -72], [58, -67], [58, -8], [29, -4], [29, 56], [-29, 56], [-29, -3]], corner: 4) }
  well = cut(well_plan, depth: $joint_z - 53$)
  sketch side_plan on xy(46) { side = polygon([[45, -90], [90, -90], [90, 10], [45, 10]]) }
  under_shelf = cut(side_plan, depth: 0.5)
  // Port walls
  inlet_wall = tube(along: [[0, $-in_y$, $in_z$], [0, $-in_y + 34*0.829$, $in_z - 34*0.559$], [0, -45, 50]], d: $in_d + 8$, bend: 30)
  exhaust_wall = tube(along: [[$ex_x$, $ex_y$, $ex_z$], [$ex_x - 15*0.49$, $ex_y - 15*0.857$, $ex_z - 15*0.15$]], d: 40)
  plug_wall = tube(along: [[$plug_x$, $plug_y$, $plug_z$], [$plug_x - 26*plug_u$, $plug_y - 26*plug_v$, $plug_z - 26*plug_w$]], d: 24)
  // The gasket face is flat, so nothing of the port and plug walls stands below it
  sketch face_plan on xy($gasket_t$) { below = rect(200, 220, center: [0, -10]) }
  gasket_face = cut(face_plan, depth: 25)
  // Bucket guides
  frame in_a = place(origin: [$in_x$, $-in_seat_y$, $seat_z$], z: [0, $-sin(in_angle)$, $cos(in_angle)$], x: [1, 0, 0])
  frame in_b = place(origin: [$-in_x$, $-in_seat_y$, $seat_z$], z: [0, $-sin(in_angle)$, $cos(in_angle)$], x: [1, 0, 0])
  frame ex_a = place(origin: [$ex_x_v$, $ex_seat_y$, $seat_z$], z: [0, $sin(ex_angle)$, $cos(ex_angle)$], x: [1, 0, 0])
  frame ex_b = place(origin: [$-ex_x_v$, $ex_seat_y$, $seat_z$], z: [0, $sin(ex_angle)$, $cos(ex_angle)$], x: [1, 0, 0])
  guide_a = tube(along: [[$in_x$, $-in_seat_y - 44.6*sin(in_angle)$, $seat_z + 44.6*cos(in_angle)$], [$in_x$, $-in_seat_y - 78.6*sin(in_angle)$, $seat_z + 78.6*cos(in_angle)$]], d: 32)
  guide_b = tube(along: [[$-in_x$, $-in_seat_y - 44.6*sin(in_angle)$, $seat_z + 44.6*cos(in_angle)$], [$-in_x$, $-in_seat_y - 78.6*sin(in_angle)$, $seat_z + 78.6*cos(in_angle)$]], d: 32)
  // Bearing walls: the camshaft goes in from the chain side through the larger bearing. rough: how the original holds its bearings is assumed
  sketch wall_a_plan on yz($cam_brg_a_x - cam_brg_a_w/2$) { wall = polygon([[-66, 51], [-6, 51], [-9, $cam_z$], [-61, $cam_z$]]) + circle(r: $cam_brg_a_od/2 + 5$, center: [$cam_y$, $cam_z$]) }
  wall_a = extrude(wall_a_plan, $cam_brg_a_w$)
  sketch wall_b_plan on yz($cam_brg_b_x - cam_brg_b_w/2$) { wall = polygon([[-64, 51], [-6, 51], [-11, $cam_z$], [-59, $cam_z$]]) + circle(r: $cam_brg_b_od/2 + 5$, center: [$cam_y$, $cam_z$]) }
  wall_b = extrude(wall_b_plan, $cam_brg_b_w$)
  sketch rocker_post_plan on yz(24) { post = polygon([[-5, 51], [17, 51], [11, $rocker_z$], [-5, $rocker_z$]]) + circle(r: 8.5, center: [$rocker_y$, $rocker_z$]) }
  rocker_post_a = extrude(rocker_post_plan, 5)
  rocker_post_b = mirror(rocker_post_a, across: yz)
  // Cuts
  sketch chamber_half on xz { dome = polygon([[0, 0], [$chamber_r$, 0], [$chamber_r$, $gasket_t$], [$chamber_r*0.85$, $gasket_t + (chamber_h-gasket_t)*0.33$], [$chamber_r*0.6$, $gasket_t + (chamber_h-gasket_t)*0.7$], [$chamber_r*0.3$, $gasket_t + (chamber_h-gasket_t)*0.93$], [0, $chamber_h$]]) }
  chamber = cut(chamber_half, axis: y)
  frame in_a_open = place(origin: [$in_x$, $-in_seat_y + 9*sin(in_angle)$, $seat_z - 9*cos(in_angle)$], z: [0, $sin(in_angle)$, $-cos(in_angle)$], x: [1, 0, 0])
  frame in_b_open = place(origin: [$-in_x$, $-in_seat_y + 9*sin(in_angle)$, $seat_z - 9*cos(in_angle)$], z: [0, $sin(in_angle)$, $-cos(in_angle)$], x: [1, 0, 0])
  frame ex_a_open = place(origin: [$ex_x_v$, $ex_seat_y - 9*sin(ex_angle)$, $seat_z - 9*cos(ex_angle)$], z: [0, $-sin(ex_angle)$, $-cos(ex_angle)$], x: [1, 0, 0])
  frame ex_b_open = place(origin: [$-ex_x_v$, $ex_seat_y - 9*sin(ex_angle)$, $seat_z - 9*cos(ex_angle)$], z: [0, $-sin(ex_angle)$, $-cos(ex_angle)$], x: [1, 0, 0])
  seat_in_a = hole(in_a_open, at: [[0, 0]], d: $in_head_d + 1$, depth: 12.1)
  seat_in_b = hole(in_b_open, at: [[0, 0]], d: $in_head_d + 1$, depth: 12.1)
  seat_ex_a = hole(ex_a_open, at: [[0, 0]], d: $ex_head_d + 1$, depth: 12.1)
  seat_ex_b = hole(ex_b_open, at: [[0, 0]], d: $ex_head_d + 1$, depth: 12.1)
  inlet_port = cut(along: [[0, $-in_y - 5*0.829$, $in_z + 5*0.559$], [0, $-in_y + 34*0.829$, $in_z - 34*0.559$]], d: $in_d$)
  inlet_a = cut(along: [[4, $-in_y + 30*0.829$, $in_z - 30*0.559$], [12, -42, 50], [$in_x$, $-in_seat_y - 26*sin(in_angle)$, $seat_z + 26*cos(in_angle)$], [$in_x$, $-in_seat_y$, $seat_z$]], d: 26, bend: 14)
  inlet_b = cut(along: [[-4, $-in_y + 30*0.829$, $in_z - 30*0.559$], [-12, -42, 50], [$-in_x$, $-in_seat_y - 26*sin(in_angle)$, $seat_z + 26*cos(in_angle)$], [$-in_x$, $-in_seat_y$, $seat_z$]], d: 26, bend: 14)
  exhaust_port = cut(along: [[$ex_x + 5*0.49$, $ex_y + 5*0.857$, $ex_z + 5*0.15$], [$ex_x - 15*0.49$, $ex_y - 15*0.857$, $ex_z - 15*0.15$]], d: $ex_d$)
  exhaust_a = cut(along: [[$ex_x - 13*0.49$, $ex_y - 13*0.857$, $ex_z - 13*0.15$], [$ex_x_v$, $ex_seat_y + 22*sin(ex_angle)$, $seat_z + 22*cos(ex_angle)$], [$ex_x_v$, $ex_seat_y$, $seat_z$]], d: 22, bend: 12)
  exhaust_b = cut(along: [[$ex_x - 13*0.49$, $ex_y - 13*0.857$, $ex_z - 13*0.15$], [$-ex_x_v$, $ex_seat_y + 22*sin(ex_angle)$, $seat_z + 22*cos(ex_angle)$], [$-ex_x_v$, $ex_seat_y$, $seat_z$]], d: 22, bend: 12)
  stem_in_a = cut(along: [[$in_x$, $-in_seat_y$, $seat_z$], [$in_x$, $-in_seat_y - 70*sin(in_angle)$, $seat_z + 70*cos(in_angle)$]], d: $stem_d + 0.04$)
  stem_in_b = cut(along: [[$-in_x$, $-in_seat_y$, $seat_z$], [$-in_x$, $-in_seat_y - 70*sin(in_angle)$, $seat_z + 70*cos(in_angle)$]], d: $stem_d + 0.04$)
  stem_ex_a = cut(along: [[$ex_x_v$, $ex_seat_y$, $seat_z$], [$ex_x_v$, $ex_seat_y + 70*sin(ex_angle)$, $seat_z + 70*cos(ex_angle)$]], d: $stem_d + 0.04$)
  stem_ex_b = cut(along: [[$-ex_x_v$, $ex_seat_y$, $seat_z$], [$-ex_x_v$, $ex_seat_y + 70*sin(ex_angle)$, $seat_z + 70*cos(ex_angle)$]], d: $stem_d + 0.04$)
  bucket_bore_a = cut(along: [[$in_x$, $-in_seat_y - in_spring*sin(in_angle)$, $seat_z + in_spring*cos(in_angle)$], [$in_x$, $-in_seat_y - 110*sin(in_angle)$, $seat_z + 110*cos(in_angle)$]], d: $bucket_d + 0.04$)
  bucket_bore_b = cut(along: [[$-in_x$, $-in_seat_y - in_spring*sin(in_angle)$, $seat_z + in_spring*cos(in_angle)$], [$-in_x$, $-in_seat_y - 110*sin(in_angle)$, $seat_z + 110*cos(in_angle)$]], d: $bucket_d + 0.04$)
  spring_well_a = cut(along: [[$ex_x_v$, $ex_seat_y + ex_spring*sin(ex_angle)$, $seat_z + ex_spring*cos(ex_angle)$], [$ex_x_v$, $ex_seat_y + 100*sin(ex_angle)$, $seat_z + 100*cos(ex_angle)$]], d: 24)
  spring_well_b = cut(along: [[$-ex_x_v$, $ex_seat_y + ex_spring*sin(ex_angle)$, $seat_z + ex_spring*cos(ex_angle)$], [$-ex_x_v$, $ex_seat_y + 100*sin(ex_angle)$, $seat_z + 100*cos(ex_angle)$]], d: 24)
  sketch tunnel_plan on xy(100) { tunnel = polygon([[-57.5, -9.5], [-57.5, -74], [-75, -74], [-75, -9.5]], corner: 3) }
  tunnel = cut(tunnel_plan, depth: 100)
  cam_seat_a = cut(along: [[-60, $cam_y$, $cam_z$], [-32, $cam_y$, $cam_z$]], d: $cam_brg_a_od$)
  cam_seat_b = cut(along: [[31, $cam_y$, $cam_z$], [45, $cam_y$, $cam_z$]], d: $cam_brg_b_od$)
  rocker_bore = cut(along: [[-40, $rocker_y$, $rocker_z$], [40, $rocker_y$, $rocker_z$]], d: $rocker_pin_d + 0.02$)
  plug_well = cut(along: [[$plug_x + 5*plug_u$, $plug_y + 5*plug_v$, $plug_z + 5*plug_w$], [$plug_x - 26*plug_u$, $plug_y - 26*plug_v$, $plug_z - 26*plug_w$]], d: 19)
  plug_thread = cut(along: [[$plug_x - 25*plug_u$, $plug_y - 25*plug_v$, $plug_z - 25*plug_w$], [$plug_x - 47*plug_u$, $plug_y - 47*plug_v$, $plug_z - 47*plug_w$]], d: 9.05)
  // Head bolts stand on the floor of the head, at the height the documented bolt length gives
  frame bolts_top = place(origin: [0, 0, 100], z: [0, 0, 1], x: [1, 0, 0])
  bolt_wells = hole(bolts_top, at: [[$bolt_x$, $bolt_y$], [$-bolt_x$, $bolt_y$], [$bolt_x$, $-bolt_y$], [$-bolt_x$, $-bolt_y$]], d: 19, depth: $100 - bolt_seat$)
  bolt_holes = hole(bolts_top, at: [[$bolt_x$, $bolt_y$], [$-bolt_x$, $bolt_y$], [$bolt_x$, $-bolt_y$], [$-bolt_x$, $-bolt_y$]], d: $head_bolt_d + 0.5$)
  ''' + BASE, 'made by cast then machine as "Casting"')

part('cover', 'Cam cover', '#8d9298', 'material "Magnesium alloy" (density: 0.0018 g/mm3)', '''
  // The outline, the top and the round bosses at the camshaft ends follow the scan (measured). Magnesium is documented (course p. 11). rough: the wall is assumed
  let low = $joint_z$
  let top = $top_z$
  sketch box_plan on yz(-80) { box = polygon([[-84, low], [-71, $115 - drop$], [-66, top - 11], [-58, top], [-14, top], [-5, top - 11], [0, $120 - drop$], [0, low]], corner: [0, 6, 6, 8, 8, 6, 6, 0]) }
  box = extrude(box_plan, 143)
  sketch bump_plan on yz(-33) { bump = polygon([[-40, low], [-40, top], [-14, top], [5, top - 11], [28, $125 - drop$], [43, $110 - drop$], [52, $95 - drop$], [60, $88 - drop$], [60, low]]) }
  bump = extrude(bump_plan, 66)
  sketch box_room_plan on yz(60) { room = polygon([[-80.5, low - 1], [-68, $114 - drop$], [-63, top - 12], [-56.5, top - $wall$], [-15, top - $wall$], [-8, top - 12], [-3, $119 - drop$], [-3, low - 1]]) }
  box_room = cut(box_room_plan, depth: 137)
  sketch bump_room_plan on yz(30) { room = polygon([[-40, low - 1], [-40, top - $wall$], [-15, top - $wall$], [3.4, top - 13.7], [26, $122.5 - drop$], [40.5, $108.2 - drop$], [49.2, $93.6 - drop$], [57, $86.5 - drop$], [57, low - 1]]) }
  bump_room = cut(bump_room_plan, depth: 60)
  // The inlet port wall of the head rises through the edge of the cover
  inlet_gap = cut(along: [[0, $-in_y - 20*0.829$, $in_z + 20*0.559$], [0, $-in_y + 34*0.829$, $in_z - 34*0.559$]], d: $in_d + 8.4$)
  ''' + BASE, 'made by cast then machine as "Casting"')

part('head_bolt', 'Head bolt M$head_bolt_d$x1.25x$bolt_len$', '#3d4147', STEEL, '''
  sketch half on xz { profile = polygon([[0, 9], [8, 9], [9, 0], [$head_bolt_d/2 - 0.02$, 0], [$head_bolt_d/2 - 0.02$, -38], [$head_bolt_d/2 - 0.64$, -39], [$head_bolt_d/2 - 0.64$, $-bolt_len$], [0, $-bolt_len$]]) }
  bolt = revolve(half, axis: y)
  ''' + BASE, 'bought')

part('plug', 'Spark plug NGK CR8EB', '#e8e6df', 'material "Ceramic and steel" (density: 0.005 g/mm3)', '''
  // Tip at the origin, 19 mm reach (documented: NGK CR8EB). rough: the plug's place in the head is inferred from the scan
  sketch half on xz { profile = polygon([[0, 1], [4.5, 1], [4.5, 20], [8, 20], [8, 30], [5, 32], [5, 48], [2.5, 50], [2.5, 58], [0, 58]]) }
  plug = revolve(half, axis: y)
  ''' + BASE, 'bought')

# ---------------------------------------------------------------- valve gear
part('valve', 'Valve', '#8b7f86', 'material "Titanium" (density: 0.0045 g/mm3)', '''
  // Titanium is documented (course p. 11)
  sketch half on xz { profile = polygon([[0, 0], [head_d/2 - 0.6, 0], [head_d/2, 0.6], [head_d/2, 1.2], [head_d/2 - 1.6, 2.8], [head_d/4, 5.5], [3.6, 11], [$stem_d/2$, 20], [$stem_d/2$, length], [0, length]]) }
  valve = revolve(half, axis: y)
  ''' + BASE, 'bought', '''param head_d: length = 30 in 20..34 "Head diameter"
  param length: length = 95 in 80..105 "Length"''')

part('spring', 'Valve spring', '#5d6ea8', 'material "Spring steel" (density: 0.00785 g/mm3)', '''
  // One spring per valve (documented). rough: wire, coils and installed height are assumed. Drawn at its full-lift length, because a drawn spring does not compress
  let drawn = installed - lift - 0.15
  spring = tube(along: helix(d: coil_d, pitch: (drawn - wire) / (coils + 1), turns: coils + 1, about: place(origin: [0, 0, seat + wire / 2 + 0.05], z: [0, 0, 1], x: [1, 0, 0])), d: wire)
  ''' + BASE, 'bought', '''param seat: length = 60 in 40..75 "Seat above the valve face"
  param installed: length = 30 in 24..36 "Installed height"
  param wire: length = 3 in 2..4 "Wire"
  param coil_d: length = 18 in 14..22 "Mean coil diameter"
  param coils: count = 4 in 3..8 "Working coils"
  param lift: length = 7 in 5..9 "Valve lift"''')

part('retainer', 'Spring cap and collets', '#9aa0a8', STEEL, '''
  sketch half on xz { profile = polygon([[$stem_d/2 + 0.02$, top - 5], [6, top - 5], [6, top - 2.5], [10.6, top - 2.5], [10.6, top], [$stem_d/2 + 0.02$, top]]) }
  cap = revolve(half, axis: y)
  ''' + BASE, 'bought', 'param top: length = 92 in 70..100 "Top above the valve face"')

part('bucket', 'Inlet bucket and shim, $bucket_finish$', '$bucket_colour$', STEEL, '''
  sketch half on xz { profile = polygon([[0, $in_top$], [$bucket_d/2 - 0.02$, $in_top$], [$bucket_d/2 - 0.02$, $in_top - 24$], [11.4, $in_top - 24$], [11.4, $in_top - 2.6$], [4, $in_top - 2.6$], [4, $in_valve_len + 0.02$], [0, $in_valve_len + 0.02$]]) }
  bucket = revolve(half, axis: y)
  // The flat top is followed as a very large roller, 3 m in radius
  frame axle = place(origin: [0, 0, $in_top - 3000$], z: [1, 0, 0], x: [0, 1, 0])
  ''' + BASE, 'bought')

part('rocker', 'Exhaust rocker', '#6f757d', STEEL, '''
  // One rocker works both exhaust valves from one lobe (documented). rough: its shape is assumed; it fits under the measured cover
  sketch arm_plan on yz(8.5) { arm = circle(r: 9, center: [$rocker_y$, $rocker_z$]) + slot(from: [$rocker_y$, $rocker_z$], to: [$ex_tip_y + 5.5*sin(ex_angle)$, $ex_tip_z + 5.5*cos(ex_angle)$], width: 11) + circle(r: 5.48, center: [$ex_tip_y + 5.5*sin(ex_angle)$, $ex_tip_z + 5.5*cos(ex_angle)$]) }
  arm_a = extrude(arm_plan, 11)
  arm_b = mirror(arm_a, across: yz)
  sketch hub_plan on yz(-19.5) { hub = circle(r: 9, center: [$rocker_y$, $rocker_z$]) }
  hub = extrude(hub_plan, 39)
  sketch spar_plan on yz(-4) { spar = polygon([[$rocker_y - 2$, $rocker_z + 1$], [$rocker_y + 2$, $rocker_z + 8.7$], [$pad_y + 2$, $pad_z + 5.6$], [$pad_y$, $pad_z$]]) + circle(r: $pad_r$, center: [$pad_y$, $pad_z$]) }
  spar = extrude(spar_plan, 8)
  bore = cut(along: [[-30, $rocker_y$, $rocker_z$], [30, $rocker_y$, $rocker_z$]], d: $rocker_pin_d + 0.03$)
  frame pivot = place(origin: [0, $rocker_y$, $rocker_z$], z: [1, 0, 0], x: [0, 1, 0])
  frame pad = place(origin: [0, $pad_y$, $pad_z$], z: [1, 0, 0], x: [0, 1, 0])
  ''' + BASE, 'made by forge then machine then heat_treat')

part('rocker_shaft', 'Rocker shaft', '#a4a9af', STEEL, '''
  sketch plan on yz(-29) { pin = circle(d: $rocker_pin_d$) }
  pin = extrude(plan, 58)
  ''' + AXIS, 'bought')

CAM = '''
  // RXV timing (documented). The front lobes stand apart and the rear lobes stand together (documented, course p. 30). rough: the lift curves, lifts and base circles are assumed. The decompressor carried on the camshaft (documented) is not drawn
  sketch shaft_plan on yz(-60) { shaft = circle(d: 20) }
  shaft = extrude(shaft_plan, 100)
  sketch seat_plan on yz($cam_brg_a_x - cam_brg_a_w/2$) { seat = circle(d: $cam_brg_a_bore$) }
  seat_a = extrude(seat_plan, $cam_brg_a_w$)
  sketch seat_b_plan on yz($cam_brg_b_x - cam_brg_b_w/2$) { seat = circle(d: $cam_brg_b_bore$) }
  seat_b = extrude(seat_b_plan, $cam_brg_b_w$)
  sketch flange_plan on yz(-70) { flange = circle(d: $cam_flange_d$) }
  flange = extrude(flange_plan, 12)
  sketch in_a_plan on yz($in_x - in_lobe_w/2$) { lobe = $inlet_lobe(HAND)$ }
  inlet_lobe_a = extrude(in_a_plan, $in_lobe_w$)
  sketch in_b_plan on yz($-in_x - in_lobe_w/2$) { lobe = $inlet_lobe(HAND)$ }
  inlet_lobe_b = extrude(in_b_plan, $in_lobe_w$)
  sketch ex_plan on yz($-ex_lobe_w/2$) { lobe = $exhaust_lobe(HAND)$ }
  exhaust_lobe = extrude(ex_plan, $ex_lobe_w$)
  hollow = cut(along: [[-59, 0, 0], [41, 0, 0]], d: 11)
  frame rim_in_a = track(in_a_plan)
  frame rim_in_b = track(in_b_plan)
  frame rim_ex = track(ex_plan)
  frame chain_seat = place(origin: [$-chain_off$, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  ''' + AXIS
part('cam_front', 'Camshaft, front', '#7c838b', STEEL, CAM.replace('HAND', '1'), 'made by forge then machine then heat_treat then grind')
part('cam_rear', 'Camshaft, rear', '#7c838b', STEEL, CAM.replace('HAND', '-1'), 'made by forge then machine then heat_treat then grind')

# ---------------------------------------------------------------- timing drive
part('cam_sprocket', 'Cam sprocket', '#8a9098', STEEL, '''
  // rough: sprocket teeth are drawn as gear teeth
  sketch plan on yz(-1.4) { s = gear($cam_teeth$, module: $chain_d(cam_teeth)/cam_teeth$) - circle(d: $cam_flange_d + 0.02$) }
  sprocket = extrude(plan, 2.8)
  ''' + AXIS, 'made by machine then heat_treat')

part('cam_chain', 'Cam chain', '#3a3d42', STEEL, '''
  // rough: drawn as a taut band; links, rollers and slack are left out. Along X from the lay shaft to the camshaft
  let far = $chain_centres$
  let r1 = $chain_d(lay_teeth)/2$
  let r2 = $chain_d(cam_teeth)/2$
  sketch near_plan on xy(1.45) { band = slot(from: [0, 0], to: [far, 0], width: 2*r1 + 5.5, end_width: 2*r2 + 5.5) - slot(from: [0, 0], to: [far, 0], width: 2*r1 - 4, end_width: 2*r2 - 4) }
  near_plates = extrude(near_plan, 1.55)
  sketch far_plan on xy(-3) { band = slot(from: [0, 0], to: [far, 0], width: 2*r1 + 5.5, end_width: 2*r2 + 5.5) - slot(from: [0, 0], to: [far, 0], width: 2*r1 - 4, end_width: 2*r2 - 4) }
  far_plates = extrude(far_plan, 1.55)
  sketch skin_plan on xy(-3) { band = slot(from: [0, 0], to: [far, 0], width: 2*r1 + 5.5, end_width: 2*r2 + 5.5) - slot(from: [0, 0], to: [far, 0], width: 2*r1 + 4.5, end_width: 2*r2 + 4.5) }
  skin = extrude(skin_plan, 6)
  ''' + BASE, 'bought')

part('chain_guide', 'Cam chain guide', '#d8d2c0', 'material "PA66" (density: 0.0012 g/mm3)', '''
  // rough: a stand-in. The catalogue gives a 177 mm guide plate for the 450; its shape and fixing are assumed
  let r1 = $chain_d(lay_teeth)/2$
  let r2 = $chain_d(cam_teeth)/2$
  sketch plan on xy(-4) { plate = polygon([[22, side*(r1 + 3.02)], [$chain_centres - 22$, side*(r2 + 3.02)], [$chain_centres - 22$, side*(r2 + 7.2)], [22, side*(r1 + 7.2)]], corner: 1.5) }
  plate = extrude(plan, 8)
  ''' + BASE, 'bought', 'param side: count = 1 in -1..1 "Which run of the chain"')

part('lay_shaft', 'Timing lay shaft', '#858b93', STEEL, '''
  // One 20-tooth sprocket is cut on the shaft at the generator end; the other and the 40-tooth gear are fitted (documented, parts catalogue)
  sketch core_plan on yz($-chain_x - 60$) { c = circle(d: $lay_brg_right_bore$) }
  core = extrude(core_plan, $2*chain_x + 60 - 1$)
  sketch left_end_plan on yz(29) { c = circle(d: $lay_brg_left_bore$) }
  left_end = extrude(left_end_plan, 14.5)
  sketch neck_plan on yz(43) { c = circle(d: $lay_brg_left_bore$) }
  neck = extrude(neck_plan, $chain_x - 43 + 2$)
  sketch tooth_plan on yz($chain_x - 1.4$) { s = gear($lay_teeth$, module: $chain_d(lay_teeth)/lay_teeth$) }
  sprocket = extrude(tooth_plan, 2.8)
  frame sprocket_seat = place(origin: [$-chain_x$, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame gear_seat = place(origin: [$primary_x$, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  ''' + AXIS, 'made by forge then machine then heat_treat')

part('lay_sprocket', 'Lay shaft sprocket', '#8a9098', STEEL, '''
  sketch plan on yz(-1.4) { s = gear($lay_teeth$, module: $chain_d(lay_teeth)/lay_teeth$) - circle(d: $lay_brg_right_bore + 0.02$) }
  sprocket = extrude(plan, 2.8)
  sketch hub_plan on yz(-9) { hub = circle(d: 26) - circle(d: $lay_brg_right_bore + 0.02$) }
  hub = extrude(hub_plan, 7.7)
  ''' + AXIS, 'made by machine then heat_treat')

part('lay_gear', 'Timing gear', '#8a9098', STEEL, '''
  sketch plan on yz(-4) { g = gear($lay_gear_teeth$, module: $primary_m$, turn: $lay_gear_turn$ deg, arcs: true, backlash: 0.15) - circle(d: $lay_brg_right_bore + 0.02$) - spin(circle(r: 8, center: [28, 0]), count: 6) }
  gear_body = extrude(plan, 8)
  ''' + AXIS, 'made by machine then heat_treat')

# ---------------------------------------------------------------- primary drive and clutch
part('primary_pinion', 'Primary pinion', '#8a9098', STEEL, '''
  // The same pinion turns the clutch gear and the timing gear (inferred: module 2.5 fits both shaft distances)
  sketch plan on yz($primary_x - primary_w/2$) { g = gear($pinion_teeth$, module: $primary_m$, arcs: true) - circle(d: $crank_nose_d + 0.02$) }
  gear_body = extrude(plan, $primary_w$)
  // rough: a hub through the crank seal, down to the main journal
  sketch hub_plan on yz($primary_x + primary_w/2 - 0.1$) { hub = circle(d: 32) - circle(d: $crank_nose_d + 0.02$) }
  hub = extrude(hub_plan, $-64.7 - primary_x - primary_w/2$)
  ''' + AXIS, 'made by machine then heat_treat')

part('hex_nut', 'Shaft nut', '#3d4147', STEEL, '''
  sketch plan on yz { nut = ngon(6, across: across) - circle(d: thread + 0.02) }
  nut = extrude(plan, height)
  ''' + AXIS, 'bought', '''param across: length = 27 in 14..36 "Across flats"
  param thread: length = 18 in 8..26 "Thread"
  param height: length = 8 in 4..16 "Height"''')

part('clutch_basket', 'Clutch housing with 56-tooth gear', '#a9adb3', 'material "Aluminium and steel" (density: 0.0034 g/mm3)', '''
  sketch gear_plan on yz($primary_x - primary_w/2$) { g = gear($clutch_teeth$, module: $primary_m$, arcs: true, backlash: 0.15, turn: $clutch_turn$ deg) - circle(d: 32) }
  primary_gear = extrude(gear_plan, $primary_w$)
  sketch back_plan on yz(-88) { b = circle(d: $plate_od + 9$) - circle(d: 32) }
  back = extrude(back_plan, 4)
  // The oil pumps are driven by a gear behind the clutch (documented). rough: its teeth and place are inferred from the case
  sketch oil_plan on yz(-70.5) { g = gear($oil_drive_teeth$, module: $oil_m$, turn: $oil_turn[0]$ deg) - circle(d: $main_brg_right_bore + 0.08$) }
  oil_gear = extrude(oil_plan, 4.5)
  sketch neck_plan on yz($primary_x - primary_w/2$) { neck = circle(d: 34) - circle(d: $main_brg_right_bore + 0.08$) }
  neck = extrude(neck_plan, $primary_w/2 - primary_x - 70.4$)
  sketch wall_plan on yz(-127) { wall = circle(d: $plate_od + 10$) - circle(d: $plate_od + 1$) - spin(rect(16, 13, center: [66, 0]), count: 12) }
  fingers = extrude(wall_plan, 39.5)
  ''' + AXIS, 'bought')

part('clutch_hub', 'Clutch hub', '#9da2a8', 'material "Aluminium" (density: 0.0027 g/mm3)', '''
  sketch plan on yz(-125) { hub = circle(d: $plate_id - 1$) - circle(d: $main_brg_right_bore + 0.02$) }
  hub = extrude(plan, 36.5)
  sketch relief on yz(-95) { r = circle(d: 86) - circle(d: 46) - spin(circle(r: 7, center: [32, 0]), count: $clutch_springs$) }
  lighten = cut(relief, depth: 30)
  sketch relief_centre on yz(-112) { r = circle(d: 45) }
  centre_room = cut(relief_centre, depth: 13)
  sketch posts on yz(-107) { p = spin(circle(r: 3.04, center: [32, 0]), count: $clutch_springs$) }
  post_holes = cut(posts, depth: 18)
  ''' + AXIS, 'bought')

part('friction_plate', 'Clutch friction plate', '#6b4a33', 'material "Friction plate" (density: 0.0025 g/mm3)', '''
  sketch plan on yz { ring = circle(d: $plate_od$) - circle(d: $plate_id$) }
  plate = extrude(plan, $friction_t - 0.02$)
  ''' + AXIS, 'bought')
part('steel_plate', 'Clutch steel plate', '#8f959c', STEEL, '''
  sketch plan on yz { ring = circle(d: $plate_od - 3$) - circle(d: $plate_id$) }
  plate = extrude(plan, thick - 0.02)
  ''' + AXIS, 'bought', 'param thick: length = 2 in 1..3 "Thickness"')

part('pressure_plate', 'Clutch pressure plate', '#a9adb3', 'material "Aluminium" (density: 0.0027 g/mm3)', '''
  sketch plan on yz(-131) { p = circle(d: $plate_od - 4$) - circle(d: 24) - spin(circle(r: 9.5, center: [32, 0]), count: $clutch_springs$) }
  plate = extrude(plan, 5.06)
  sketch cup_plan on yz(-127) { cups = spin(circle(r: 10.4, center: [32, 0]) - circle(r: 4, center: [32, 0]), count: $clutch_springs$) }
  cups = extrude(cup_plan, 1)
  ''' + AXIS, 'bought')

part('clutch_spring', 'Clutch spring and screw', '#5d6ea8', STEEL, '''
  // Free length 46 mm (documented, printed for the 550). rough: drawn as a sleeve at its assumed fitted length, with its screw
  sketch sleeve_plan on yz(-137.9) { sleeve = circle(d: 17) - circle(d: 12) }
  sleeve = extrude(sleeve_plan, 10.86)
  sketch cap_plan on yz(-139.9) { cap = circle(d: 17) }
  cap = extrude(cap_plan, 2)
  sketch screw_plan on yz(-139.9) { screw = circle(d: 6) }
  screw = extrude(screw_plan, 32)
  ''' + AXIS, 'bought')

part('push_rod', 'Clutch lifter', '#8f959c', STEEL, '''
  sketch plan on yz(-134) { rod = circle(d: 23.9) }
  cap = extrude(plan, 2.96)
  sketch stem_plan on yz(-131.2) { rod = circle(d: 12) }
  stem = extrude(stem_plan, 12)
  ''' + AXIS, 'bought')

# ---------------------------------------------------------------- gearbox
part('mainshaft', 'Gearbox primary shaft with gears', '#858b93', STEEL, '''
  // Order from the generator side: 2nd, 4th, 3rd, 5th (documented, manual p. 137), then 1st cut on the shaft. rough: gear planes, widths and modules are assumed or calculated; dogs, bushes and circlips are not drawn
  sketch core_plan on yz(-42.8) { c = circle(d: 21) }
  core = extrude(core_plan, $main_brg_left_x - main_brg_left_w/2 - 0.3 + 42.8$)
  sketch right on yz(-112) { c = circle(d: $main_brg_right_bore$) }
  right_end = extrude(right, 69.3)
  // Clutch nut thread
  sketch nut_plan on yz(-119) { c = circle(d: $clutch_nut_d$) }
  nut_end = extrude(nut_plan, 7.1)
  sketch left on yz($main_brg_left_x - main_brg_left_w/2 - 0.3$) { c = circle(d: $main_brg_left_bore$) }
  left_end = extrude(left, $main_brg_left_w + 0.2$)
  $main_gears$
  frame clutch_nut_seat = place(origin: [-117.04, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  $spring_frames$
  ''' + AXIS, 'made by forge then machine then heat_treat')

part('output_shaft', 'Gearbox secondary shaft', '#858b93', STEEL, '''
  sketch core_plan on yz(-41.8) { c = circle(d: $out_brg_left_bore$) }
  core = extrude(core_plan, 86.7)
  sketch right on yz(-55.8) { c = circle(d: $out_brg_right_bore$) }
  right_end = extrude(right, 14.1)
  sketch left on yz(44.8) { c = circle(d: $out_brg_left_bore$) }
  left_end = extrude(left, $out_end - 44.8$)
  // The collar runs in the 32 x 40 x 5 seal and stops the sprocket (measured)
  sketch collar_plan on yz($out_brg_left_x + out_brg_left_w/2 + 0.05$) { c = circle(d: $out_seal_bore$) - circle(d: $out_brg_left_bore - 0.1$) }
  collar = extrude(collar_plan, $collar_end - out_brg_left_x - out_brg_left_w/2 - 0.05$)
  frame sprocket_seat = place(origin: [$collar_end + 0.05$, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  end_hole = cut(along: [[$out_end + 1$, 0, 0], [$out_end - 22$, 0, 0]], d: 10)
  ''' + AXIS, 'made by forge then machine then heat_treat')

part('output_gear', 'Gearbox secondary gear', '#8a9098', STEEL, '''
  sketch plan on yz($-gear_w/2$) { g = gear(teeth, module: pitch_size, arcs: true, turn: phase) - circle(d: $out_brg_left_bore + 0.06$) }
  gear_body = extrude(plan, $gear_w$)
  ''' + AXIS, 'made by machine then heat_treat', '''param teeth: count = 31 in 20..34 "Teeth"
  param pitch_size: length = 2.6 in 2..3.5 "Tooth module"
  param phase: angle = 0 in 0..20 "Tooth phase"''')

part('bearing', 'Ball or needle bearing', '#c8ccd1', 'material "Bearing steel" (density: 0.0078 g/mm3)', '''
  // rough: drawn as a plain ring
  sketch plan on xy { ring = circle(d: outer - 0.02) - circle(d: bore + 0.02) }
  bearing = extrude(plan, width, both: true)
  ''' + BASE, 'bought', '''param bore: length = 25 in 5..45 "Bore"
  param outer: length = 52 in 12..80 "Outside diameter"
  param width: length = 15 in 4..30 "Width"''')

ROLLERS = '''
  sketch rings_plan on xy { rings = circle(d: $out_brg_left_od - 0.02$) - circle(d: 46.5) + circle(d: 31.5) - circle(d: $out_brg_left_bore + 0.02$) }
  rings = extrude(rings_plan, $out_brg_left_w$, both: true)
  sketch rollers_plan on xy { rollers = spin(circle(r: 3.74, center: [19.5, 0]), count: 13) }
  rollers = extrude(rollers_plan, 11, both: true)
  // The lips stand just clear of the rollers
  sketch lip_plan on xy(5.55) { lip = circle(d: $out_brg_left_od - 0.02$) - circle(d: 44)%s }
  lip = extrude(lip_plan, 1.95)
  lip_far = mirror(lip, across: xy)
  ''' + BASE

part('roller_bearing', 'Output shaft roller bearing', '#c8ccd1', 'material "Bearing steel" (density: 0.0078 g/mm3)', '''
  // The outer ring's lips and the 13 rollers are documented (service manual pp. 3-77 to 3-80). rough: ring thickness and roller size are assumed. The photographs do not show the inner ring, so it is drawn without lips (assumed). The cage is not drawn'''
     + ROLLERS % '', 'bought')

part('nup_bearing', 'Input shaft roller bearing, NUP 205 ECP', '#d08a3c', 'material "Bearing steel" (density: 0.0078 g/mm3)', '''
  // In place of a ball bearing of the same documented size (decision D-30). rough: ring thickness, rollers and their number are assumed, and the cage is not drawn'''
     + ROLLERS % ' + circle(d: 34) - circle(d: $out_brg_left_bore + 0.02$)', 'bought')

part('shift_drum', 'Selector drum', '#70767e', 'material "Aluminium" (density: 0.0027 g/mm3)', '''
  // Aluminium is documented (course p. 38). rough: the drum and the runs of its three tracks are assumed; the bearing sizes are documented
  sketch plan on yz(-39.5) { d = circle(r: $drum_r$) }
  drum = extrude(plan, 81)
  sketch ends_plan on yz(-51.8) { d = circle(d: $drum_brg_right_bore$) }
  right_end = extrude(ends_plan, 51.8)
  sketch left_end_plan on yz(0) { d = circle(d: $drum_brg_left_bore$) }
  left_end = extrude(left_end_plan, 48.9)
  sketch tracks on xy { a = rect(7, 8, center: [-19, $drum_r$])
    b = rect(7, 8, center: [0, $drum_r$])
    c = rect(7, 8, center: [22, $drum_r$]) }
  track_cut = cut(tracks, axis: x)
  ''' + AXIS, 'made by machine then heat_treat')

part('fork_shaft', 'Fork shaft', '#a4a9af', STEEL, '''
  sketch plan on yz { s = circle(d: 11.9) }
  shaft = extrude(plan, length)
  ''' + AXIS, 'bought', 'param length: length = 93 in 60..100 "Length"')

part('selector_shaft', 'Gear lever shaft', '#a4a9af', STEEL, '''
  // The end and its place are measured. rough: the pawls and ratchet on the clutch side are drawn as one plate
  sketch plan on yz(-70) { s = circle(d: 12.5) }
  shaft = extrude(plan, $sel_end + 70$)
  sketch land_plan on yz(-62) { s = circle(d: 13.9) }
  land = extrude(land_plan, 126)
  sketch plate_plan on yz(-70) { p = slot(from: [0, 0], to: [$drum_y - sel_y$, $drum_z - sel_z$], width: 15, end_width: 34) }
  plate = extrude(plate_plan, 3.5)
  ''' + AXIS, 'made by machine')

part('front_sprocket', 'Front sprocket', '#8a9098', STEEL, '''
  // 520 chain (assumed), 15.875 mm pitch
  sketch plan on yz { s = gear($front_teeth$, module: $15.875/sin(180/front_teeth)/front_teeth$) - circle(d: $out_brg_left_bore + 0.04$) }
  sprocket = extrude(plan, 5.8)
  sketch hub_plan on yz(5.7) { h = circle(d: 40) - circle(d: $out_brg_left_bore + 0.04$) }
  hub = extrude(hub_plan, 4)
  ''' + AXIS, 'bought')

part('oil_seal', 'Oil seal', '#26282b', 'material "NBR" (density: 0.0014 g/mm3)', '''
  sketch plan on xy { ring = circle(d: outer - 0.02) - circle(d: inner + 0.02) }
  seal = extrude(plan, width, both: true)
  ''' + BASE, 'bought', '''param inner: length = 32 in 8..40 "Inside"
  param outer: length = 40 in 14..52 "Outside"
  param width: length = 5 in 3..8 "Width"''')

part('bearing_ring', 'Retaining ring for the output shaft bearing', '#c3c7cc', STEEL, '''
  // Base: the gearbox floor. The circlip in the photograph is not drawn, because its place cannot be read
  sketch plan on xy { ring = circle(d: $out_ring_od - 0.02$) - circle(d: $out_ring_bore$) }
  ring = extrude(plan, $out_ring_w$)
  ''' + BASE, 'bought')

part('bearing_plate', 'Plate for the retaining ring', '#c9a53c', STEEL, '''
  // Base: the gearbox floor at the screw, X toward the output shaft. rough: outline simplified from the photograph, thickness assumed
  sketch plan on xy(-2) { plate = polygon([[10.5, -6], [10.5, 6], [-2, 8.5], [-6.5, 4], [-6.5, -4], [-2, -8.5]], corner: 1.5) - circle(d: 6) }
  plate = extrude(plan, 2)
  ''' + BASE, 'bought')

part('plate_screw', 'Screw for the retaining plate', '#3d4147', STEEL, '''
  // rough: size and length are assumed. The thread is drawn plain at its tapping size
  sketch head_plan on xy(-5) { head = circle(d: 10.5) }
  head = extrude(head_plan, 3)
  sketch shank_plan on xy(-2) { shank = circle(d: 4.96) }
  shank = extrude(shank_plan, 10)
  ''' + BASE, 'bought')

# ---------------------------------------------------------------- starting and charging
part('starter', 'Starter motor', '#2d3035', 'material "Starter motor" (density: 0.0042 g/mm3)', '''
  // 12 V 480 W (documented). The rear end follows the scan. rough: the body is drawn 42 mm in diameter to clear the case halves; the scan gives about 48.7 mm. Its nose length is assumed
  sketch body on yz(-48) { b = circle(d: 42) }
  motor = extrude(body, 87.5)
  // The photographed nose stands 3.8 mm from the measured body axis; the two readings differ by about their uncertainty
  sketch nose_plan on yz(39.4) { n = circle(d: 27.9, center: [$nose_y - start_y$, $nose_z - start_z$]) }
  nose = extrude(nose_plan, 18.7)
  sketch pinion_plan on yz(58) { g = gear($st[0]$, module: 1, turn: $st_turn[0]$ deg, center: [$nose_y - start_y$, $nose_z - start_z$]) }
  pinion = extrude(pinion_plan, 23)
  ''' + AXIS, 'bought')
part('starter_double', 'Starter double gear', '#8a9098', STEEL, '''
  // Tooth counts are documented. rough: modules, planes and shaft places are assumed
  sketch large_plan on yz(76) { g = gear($st[1]$, module: 1, turn: $st_turn[1]$ deg) - circle(d: $double_pin_d + 0.04$) }
  large = extrude(large_plan, 5)
  sketch small_plan on yz(70.9) { g = gear($st[2]$, module: 2, turn: $st_turn[2]$ deg) - circle(d: $double_pin_d + 0.04$) }
  small = extrude(small_plan, 5.2)
  ''' + AXIS, 'bought')
part('starter_idler', 'Starter intermediate gear', '#8a9098', STEEL, '''
  sketch plan on yz(71) { g = gear($st[3]$, module: 2, turn: $st_turn[3]$ deg) - circle(d: $idler_pin_d + 0.04$) }
  gear_body = extrude(plan, 4.8)
  ''' + AXIS, 'bought')
part('starter_ring', 'Starter gear on the crank', '#8a9098', STEEL, '''
  sketch plan on yz($start_x - 3.5$) { g = gear($st[4]$, module: 2, turn: $st_turn[4]$ deg) - circle(d: $ring_brg_od$) - spin(circle(r: 8, center: [35, 0]), count: 6) }
  gear_body = extrude(plan, 7)
  sketch hub_plan on yz($start_x + 3.4$) { h = circle(d: 40) - circle(d: $ring_brg_od$) }
  hub = extrude(hub_plan, $fly_x - start_x - 4.4$)
  ''' + AXIS, 'bought')
part('gear_pin', 'Starter gear shaft', '#a4a9af', STEEL, '''
  sketch plan on yz { s = circle(d: dia) }
  pin = extrude(plan, length)
  ''' + AXIS, 'bought', '''param dia: length = 10 in 6..14 "Diameter"
  param length: length = 34 in 6..50 "Length"''')
part('one_way_clutch', 'Starter one-way clutch', '#c8ccd1', 'material "Bearing steel" (density: 0.006 g/mm3)', '''
  sketch cage_plan on yz(75) { c = circle(d: 58) - circle(d: 40.1) }
  cage = extrude(cage_plan, 11)
  sketch ring_plan on yz(74.6) { c = circle(d: 98) - circle(d: 57.9) }
  ring = extrude(ring_plan, $fly_x - 74.6$)
  ''' + AXIS, 'bought')
part('flywheel', 'Flywheel', '#44484e', 'material "Steel with magnets" (density: 0.0073 g/mm3)', '''
  sketch half on xy { profile = polygon([[$fly_x$, $ring_brg_bore/2 + 0.05$], [90, $ring_brg_bore/2 + 0.05$], [90, 12.02], [115, 10.02], [115, 18], [96, 18], [96, $fly_r - 7$], [$fly_x + fly_len$, $fly_r - 7$], $rim$]) }
  flywheel = revolve(half, axis: x)
  ''' + AXIS, 'bought')
part('stator', 'Stator', '#b06a2c', 'material "Copper and iron" (density: 0.0065 g/mm3)', '''
  // 12 V 350 W (documented)
  sketch plan on yz(98) { s = circle(r: $fly_r - 9$) - circle(d: 42) }
  stator = extrude(plan, $stator_len$)
  ''' + AXIS, 'bought')

# ---------------------------------------------------------------- oil and water
part('oil_pump', 'Oil pumps, feed and scavenge', '#8f6f3a', 'material "Aluminium and steel" (density: 0.004 g/mm3)', '''
  // Feed and scavenge pumps on one shaft, driven by gears behind the clutch (documented); rotor sets 19 and 8 mm wide (documented). Their place follows two screw holes in the case photographs. rough: the housing is a stand-in
  sketch body on yz(-64.5) { b = circle(d: 38) - circle(d: $oil_pump_pin_d + 0.02$) }
  housing = extrude(body, 12)
  ''' + AXIS, 'bought')
part('small_gear', 'Oil pump gear', '#8a9098', STEEL, '''
  sketch plan on yz { g = gear(teeth, module: size, turn: phase) - circle(d: bore + 0.02) }
  gear_body = extrude(plan, 4.5)
  ''' + AXIS, 'bought', '''param teeth: count = 22 in 8..40 "Teeth"
  param size: length = 1.5 in 1..2.5 "Module"
  param phase: angle = 0 in 0..40 "Tooth phase"
  param bore: length = 10 in 5..30 "Bore"''')
part('impeller', 'Water pump impeller', '#9aa0a8', 'material "Aluminium" (density: 0.0027 g/mm3)', '''
  // Centrifugal, on the clutch end of the lay shaft. The manual gives a drive ratio of 44/22, which the 40-tooth gear does not match; this is not resolved
  sketch disc_plan on yz(-108) { d = circle(d: 40) - circle(d: $lay_brg_right_bore + 0.02$) }
  disc = extrude(disc_plan, 2)
  sketch vanes_plan on yz(-117) { v = spin(rect(12, 2, center: [13, 0]), count: 6) + circle(d: 16) - circle(d: $lay_brg_right_bore + 0.02$) }
  vanes = extrude(vanes_plan, 9.1)
  ''' + AXIS, 'bought')
part('oil_filter', 'Oil filter element', '#c9a24a', 'material "Filter paper and steel" (density: 0.0009 g/mm3)', '''
  sketch plan on yz(-124) { f = circle(d: 54) - circle(d: 20) }
  element = extrude(plan, 38.06)
  ''' + AXIS, 'bought')

# ---------------------------------------------------------------- covers
part('generator_cover', 'Generator cover', '#9a9ea4', 'material "Magnesium alloy" (density: 0.0018 g/mm3)', '''
  // Magnesium is documented (course p. 11). Dome, face and outline measured on the scan. rough: the wall is assumed
  sketch base_plan on yz($gasket_left + 0.5$) { base = $gen_outline$ }
  base = extrude(base_plan, 9)
  sketch dome_half on xy { dome = polygon([[88, 0], [88, 70], [97, 68], [122, $gen_cover_r + 1.5$], [128, 60], [134, 54], [140, 37], [$gen_cover_x$, 12], [$gen_cover_x$, 0]]) }
  dome = revolve(dome_half, axis: x)
  sketch room_half on xy { room = polygon([[80, 0], [80, 59], [125.5, 59], [131, 53], [137, 35], [141, 12], [141, 0]]) }
  room = cut(room_half, axis: x)
  sketch base_room_plan on yz($gasket_left + 5$) { room = offset($gen_outline$, -6) }
  base_room = cut(base_room_plan, depth: 6)
  sketch stator_boss_plan on yz(128.74) { boss = circle(d: 60) - circle(d: 42) }
  stator_boss = extrude(stator_boss_plan, 11)
  ''' + AXIS, 'made by cast then machine as "Casting"')
for side, face, outline in (('generator', '$gasket_left + 0.03$', '$gen_outline$'), ('clutch', '$-gasket_right - 0.47$', '$clu_outline$')):
    part(f'{side}_gasket', f'{side.capitalize()} cover gasket', '#7d8a5a', 'material "Gasket paper" (density: 0.0012 g/mm3)', '''
  // rough: drawn as a plain band round the measured outline of the cover, 0.44 mm thick (assumed)
  sketch plan on yz(FACE) { band = OUTLINE - offset(OUTLINE, -3) }
  gasket = extrude(plan, 0.44)
  '''.replace('FACE', face).replace('OUTLINE', outline) + (AXIS if side == 'generator' else BASE), 'bought')
part('clutch_casing', 'Clutch-side cover', '#9a9ea4', CASE, '''
  // Outline and clutch opening measured on the scan. rough: the wall and the inside are assumed
  sketch base_plan on yz(-92) { base = $clu_outline$ }
  flange = extrude(base_plan, $92 - gasket_right - 0.5$)
  sketch ring_plan on yz(-122) { ring = circle(r: $clu_cover_r + 3$, center: [$main_y$, $main_z$]) }
  ring = extrude(ring_plan, 32)
  sketch filter_plan on yz(-93) { ring = circle(r: $filter_r + 4$, center: [$filter_y$, $filter_z$]) }
  filter_house = extrude(filter_plan, 8)
  sketch pump_plan on yz(-105) { ring = circle(r: 27, center: [$pump_y$, $pump_z$]) }
  pump_house = extrude(pump_plan, 20)
  sketch clutch_room_plan on yz(-70) { room = circle(r: 76.5, center: [$main_y$, $main_z$]) }
  clutch_room = cut(clutch_room_plan, depth: 60)
  sketch timing_room_plan on yz(-76.5) { room = circle(r: 54, center: [$lay_y$, $lay_z$]) & offset($clu_outline$, -3) }
  timing_room = cut(timing_room_plan, depth: 10)
  sketch base_room_plan on yz(-76) { room = offset($clu_outline$, -6) }
  base_room = cut(base_room_plan, depth: 10)
  crank_room = cut(along: [[-97, 0, 0], [-60, 0, 0]], d: 36)
  filter_room = cut(along: [[-130, $filter_y$, $filter_z$], [-85.9, $filter_y$, $filter_z$]], d: 58)
  lay_bore = cut(along: [[-130, $lay_y$, $lay_z$], [-60, $lay_y$, $lay_z$]], d: 14)
  ''' + BASE, 'made by cast then machine as "Casting"')
part('clutch_cover', 'Clutch cover', '#8d9298', 'material "Magnesium alloy" (density: 0.0018 g/mm3)', '''
  // Magnesium and five screws are documented. Face and edge measured on the scan
  sketch half on xy { shell = polygon([[-122.04, 76], [-122.04, $clu_cover_r + 3$], [-136, 78], [-143, 69], [-147, 51], [$-clu_cover_x$, 20], [$-clu_cover_x$, 0], [-147, 0], [-147, 20], [-144, 50], [-140, 67], [-134, 74]]) }
  cover = revolve(half, axis: x)
  ''' + AXIS, 'made by cast then machine as "Casting"')
part('filter_cap', 'Oil filter cap', '#8d9298', CASE, '''
  sketch half on xy { shell = polygon([[-93.04, 29.5], [-93.04, $filter_r + 2$], [-98, $filter_r$], [-126, 30], [$-filter_x$, 10], [$-filter_x$, 0], [-126, 0], [-125, 27], [-97, 29.5]]) }
  cap = revolve(half, axis: x)
  ''' + AXIS, 'made by cast then machine as "Casting"')
part('pump_cover', 'Water pump cover', '#8d9298', CASE, '''
  // Centre, face and inlet spout measured on the scan
  sketch half on xy { shell = polygon([[-105.04, 23], [-105.04, 27], [-119, 25], [-121, 16], [-130, 10], [-137, 8], [-137, 0], [-119, 0], [-118.5, 21]]) }
  cover = revolve(half, axis: x)
  spout = tube(along: [[-128, 0, 0], [-128, -61, -8]], d: 19)
  spout_bore = cut(along: [[-128, 0, 0], [-128, -62, -8.1]], d: 14)
  eye = cut(along: [[-128, 0, 0], [-118, 0, 0]], d: 14)
  ''' + AXIS, 'made by cast then machine as "Casting"')

part('throttle', 'Throttle body', '#9a9ea4', 'material "Aluminium" (density: 0.0027 g/mm3)', '''
  // Bore documented. rough: length, spindle, lever and injector are stand-ins
  sketch plan on xy(18) { body = circle(d: $throttle_d + 9$) - circle(d: $throttle_d$) }
  body = extrude(plan, 60)
  sketch flare on xz { f = polygon([[$throttle_d/2$, 78], [$throttle_d/2 + 4.4$, 78], [$throttle_d/2 + 9$, 90], [$throttle_d/2 + 6$, 90]]) }
  trumpet = revolve(flare, axis: y)
  spindle = tube(along: [[-34, 0, 48], [34, 0, 48]], d: 9)
  spindle_boss = tube(along: [[$throttle_d/2 + 1$, 0, 48], [32, 0, 48]], d: 18)
  sketch plate_plan on xy(47) { p = circle(d: $throttle_d - 0.1$) }
  butterfly = extrude(plate_plan, 2)
  injector = tube(along: [[0, $throttle_d/2 + 1.5$, 44], [0, $throttle_d/2 + 26$, 70]], d: 13)
  ''' + BASE, 'bought')
part('inlet_rubber', 'Inlet rubber', '#26282b', 'material "Rubber" (density: 0.0012 g/mm3)', '''
  sketch half on xz { p = polygon([[$in_d/2$, 0.05], [26, 0.05], [26, 5], [$in_d/2 + 5$, 7], [$throttle_d/2 + 8.5$, 17], [$throttle_d/2 + 8.5$, 30], [$throttle_d/2 + 4.55$, 30], [$throttle_d/2 + 4.55$, 17.9], [$throttle_d/2$, 17.9]]) }
  rubber = revolve(half, axis: y)
  ''' + BASE, 'bought')
part('oil_cooler', 'Proposed oil cooler', '#d08a3c', 'material "Aluminium and oil" (density: 0.0009 g/mm3)', '''
  // rough: a stand-in for size only. The decision sets about 45 W/K at 70 mph; the core size, the tanks, the unions and the place on the bike are assumed. The thermostat and hoses are not drawn
  sketch core_plan on xz(-16) { core = rect(240, 110) }
  core = extrude(core_plan, 32)
  sketch tank_plan on xz(-20) { tank = rect(30, 120, center: [134, 0]) + rect(30, 120, center: [-134, 0]) }
  tanks = extrude(tank_plan, 40)
  unions = tube(along: [[134, 0, 59], [134, 0, 85]], d: 16)
  union_far = tube(along: [[-134, 0, 59], [-134, 0, 85]], d: 16)
  ''' + BASE, 'bought')
part('case_screw', 'Crankcase screw', '#3d4147', STEEL, '''
  // Seven M7 and seven M6 (documented). rough: the thread is drawn plain at its tapping size, and the screw at each place is assumed from the case's seats
  sketch half on xz { p = polygon([[0, 6], [6, 6], [6, 0], [size/2, 0], [size/2, -12], [(size - 1)/2 - 0.02, -12.5], [(size - 1)/2 - 0.02, -length], [0, -length]]) }
  screw = revolve(half, axis: y)
  ''' + BASE, 'bought', '''param length: length = 65 in 30..90 "Length"
  param size: length = 6 in 5..8 "Thread"''')
