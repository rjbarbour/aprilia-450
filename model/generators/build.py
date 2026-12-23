import json
import math
OIL=json.load(open('/home/claude/gen/oil.json'))
FOUT=[0]+OIL['out']; PUO=[0]+OIL['pu']; BNO=[0]+OIL['bn']
_g=math.hypot(*OIL['G']); RAD=[0,round(OIL['G'][0]/_g,5),round(OIL['G'][1]/_g,5)]
t1=math.radians(49.9); t2=math.radians(27.1)
F=[0,-round(math.sin(t1),5),round(math.cos(t1),5)]; R=[0,round(math.sin(t2),5),round(math.cos(t2),5)]; nF=[-x for x in F]; nR=[-x for x in R]
AX={'front':{'up':F,'dn':nF,'in':[0,-0.558,0.830],'ex':[0,-0.913,0.408],'thr':[0,0.106,0.994],'side':'-x','oside':'+x'},
    'rear':{'up':R,'dn':nR,'in':[0,0.193,0.981],'ex':[0,0.684,0.730],'thr':[0,-0.483,0.875],'side':'+x','oside':'-x'}}
def neg(v): return [-a for a in v]
steps=[]
def S(title,note,moves,**kw):
    d={"title":title,"moves":moves}
    if note: d["note"]=note
    d.update(kw); steps.append(d)
def add(b,on,frm,by=None,**kw):
    d={"add":b,"on":on,"from":frm}
    if by: d["by"]=by
    d.update(kw); return d
BOLT={'front':[0,0.8694,-0.4941],'rear':nR}
m=[{"on":"crank","up":"+z"}]
for c in ('front','rear'):
    a=AX[c]
    m+=[add(c+'_rod_shell','crank',a['up']),add(c+'_rod','crank',a['up']),add(c+'_cap',c+'_rod',a['dn']),add([c+'_bolt_a',c+'_bolt_b'],c+'_cap',BOLT[c],'screw')]
S("Bolt the rods to the crank","On the bench. Blow through the crank's oil drillings first: oil must pass from each main journal to both ends of the cross hole in the crankpin. Each shell pair is two halves: one in the rod, one in the cap. Oil them and match each cap to its rod. The bolts pass through the cap and screw into the rod; their ground shanks locate the cap. Tighten them by stretch, or by torque and angle, to the bolt maker's figure. The front cylinder's rod sits on the right, the rear one on the left.",m)
S("Fit the right case bearings and the oilway plugs","Blow the oil drillings through first. Fit the two flush taper plugs with thread sealant: the M10 x 1 in the larger boss on the front face, which closes the outer end of the pump's pressure drilling, and the M8 x 1 in the smaller boss beside it, which closes the right main bearing's feed. Neither torque is set. Then warm the case and press in the grooved main shells, the mainshaft bearing and the output bearing from the inside, with the shell joints clear of the oil hole and each shell's feed hole in line with the drilling in the case.",
  [add('pressure_plug','case_right',PUO,'screw'),add('main_feed_plug','case_right',RAD,'screw'),add(['main_shell_right','main_bearing_right','out_bearing_right'],'case_right','+x','press')])
S("Lower the crank into the right case","Lay the right case outer side down. Guide each rod into its half of the cylinder mouth as the crank goes down into the main bearing.",
  [add('case_right','crank','-x'),{"on":"case_right","up":"+x"}])
S("Build up the output shaft","Slide the five driven gears onto the output shaft. The selector forks, dogs and circlips are not drawn; carry them over from the original gearbox.",
  [add(['output_gear_5','output_gear_4','output_gear_3','output_gear_2','output_gear_1'],'output_shaft','+x')])
S("Drop in the gearbox shafts and drum","Lower the mainshaft and the output shaft into their bearings together, then the selector drum.",
  [add('mainshaft','case_right','+x'),add('output_shaft','case_right','+x'),add('shift_drum','case_right','+x')])
S("Fit the left case bearings","Grooved main shells with the feed hole in line with the drilling, mainshaft bearing and output bearing from the inside. Fit the retaining plate over the output bearing and tighten its three M5 screws to 6 N·m with thread-locker. The lay shaft's small ball bearing goes in from the outside against its shoulder; fit the circlip in the groove behind it and check that it has sprung fully home.",
  [add(['main_shell_left','main_bearing_left','out_bearing_left'],'case_left','-x','press'),add('bearing_plate','case_left','-x'),add(['plate_screw_1','plate_screw_2','plate_screw_3'],'bearing_plate','-x','screw'),add('lay_bearing_left','case_left','+x','press'),add('lay_circlip','case_left','+x')])
SCREWS=json.load(open('/home/claude/gen/screws.json'))
S("Close the cases","Run a bead of sealant round the joint face and lower the left case on. Fit the sixteen joint screws from the left: seven M7 and nine M6, in the three lengths on the buying list, the longest in the alternator chest and the shortest beside the swingarm pivot. Tighten them in stages, working outward from the crank. Their torque is not set yet: the original's figures have not been read from the manual, and the positions here are not the original's.",
  [add('case_left','case_right','+x'),add(['case_screw_%d'%i for i in range(1,len(SCREWS)+1)],'case_left','+x','screw')])
S("Fit the lay shaft and its gear","Press the 38-tooth gear onto the lay shaft from its plain end, up against the hub. Then push the shaft through both case walls from the right, into its ball bearing on the left.",
  [add('lay_gear','lay_shaft','+x','press'),add('lay_shaft','case_right','-x')])
m=[{"on":"case_right","up":"+z"}]
for c in ('front','rear'):
    a=AX[c]
    m+=[add([c+'_ring_oil',c+'_ring_second',c+'_ring_top'],c+'_piston',a['up']),add(c+'_piston',c+'_rod',a['up']),add(c+'_pin',c+'_piston','+x'),add(c+'_clip_a',c+'_piston','+x'),add(c+'_clip_b',c+'_piston','-x')]
S("Fit the pistons","Stand the cases upright. Fit the three rings to each piston with the gaps 120 degrees apart. Turn the crank until the rod is at the top of its stroke, where the pin bore stands clear of the deck, oil the pin, push it through and spring a new wire circlip into the groove at each end of the pin bore. Check that each has seated all round: a circlip that comes out lets the pin score the bore. The inlet pockets face the valley between the cylinders.",m)
S("Slide the barrels over the pistons","Oil the bores. Compress the rings and lower each barrel over its piston until its spigot seats in the case with its O-ring (not drawn).",
  [add('front_barrel','case_right',F),add('rear_barrel','case_right',R)])
for c in ('front','rear'):
    a=AX[c]; h=c+'_head'
    m=[add([c+'_in_a_valve',c+'_in_b_valve'],h,neg(a['in'])),add([c+'_ex_a_valve',c+'_ex_b_valve'],h,neg(a['ex'])),
       add([c+'_in_a_spring',c+'_in_b_spring',c+'_in_a_retainer',c+'_in_b_retainer'],h,a['in']),
       add([c+'_ex_a_spring',c+'_ex_b_spring'],h,a['up']),
       add([c+'_ex_a_retainer',c+'_ex_b_retainer'],h,a['up'],slide=[round(12*v,3) for v in a['ex']]),
       add([c+'_in_a_bucket',c+'_in_b_bucket'],h,a['in']),
       add(c+'_plug',h,a['up'],'screw')]
    S("Build up the %s head"%c,"On the bench. Lap the valves, then fit springs, retainers and collets with a spring compressor, and set the inlet buckets on their shims. Tilt each exhaust spring over its stem: the cam box wall overhangs the valve's own line, so the spring will not drop straight down it. The valve guides, seats, collets and stem seals are not drawn.",m)
S("Fit the gaskets and heads","Lay a head gasket on each barrel and lower the heads on.",
  [add('front_gasket','front_barrel',F),add('front_head','front_barrel',F),add('rear_gasket','rear_barrel',R),add('rear_head','rear_barrel',R)])
S("Fit the eight head studs","Each stud is drawn with its nut. Pass the four M10 x 1.25 studs of each cylinder down through head and barrel, screw them into the case hand tight with thread-locker, then tighten the nuts in a cross pattern: 30 N·m, then 50 N·m, as the original.",
  [add(['front_stud_1','front_stud_2','front_stud_3','front_stud_4'],'front_head',F,'screw'),add(['rear_stud_1','rear_stud_2','rear_stud_3','rear_stud_4'],'rear_head',R,'screw')])
S("Fit the timing gears and front cam chain","Turn the engine right side up. Press the 25-tooth timing gear onto the crank with its mark in line with the lay gear's. Loop the front chain round the lay shaft's sprocket and feed it up the tunnel. The chain guides and tensioner are not drawn.",
  [{"on":"case_right","up":"-x"},add('timing_gear','crank','-x','press'),add('front_chain','lay_shaft','-x')])
S("Fit the primary drive, oil pump and clutch","Fit the 22-tooth pinion to the crank, then the oil pump and its gear. Screw the oil pressure relief valve, with its washer, into the floor of the clutch chest below the crank. Slide on the clutch basket, hub, plates and pressure plate, with the hub nut, release pushrod and release bearing carried over from the original engine. The clutch springs, their screws, the hub nut and the release mechanism are not drawn.",
  [add('primary_pinion','crank','-x','press'),add('oil_pump','case_right','-x'),add('oil_pump_gear','case_right','-x'),add('relief_valve','case_right','-x','screw'),add('clutch_basket','mainshaft','-x'),add('clutch_hub','mainshaft','-x'),add('clutch_pack','clutch_hub','-x'),add('pressure_plate','clutch_hub','-x')])
S("Fit the clutch cover","Press the lay shaft's outer bearing into the cover, then fit the cover with its gasket. The cover screws are not drawn.",
  [add('lay_bearing_right','right_cover','+x','press'),add('right_cover','case_right','-x')])
S("Fit the rear cam chain and starter gears","Turn the engine left side up. Fit the lay shaft's left sprocket and loop the rear chain up its tunnel. Then fit the starter gear with its one-way clutch and the two idlers.",
  [{"on":"case_left","up":"+x"},add('lay_sprocket_left','lay_shaft','+x'),add('rear_chain','lay_shaft','+x'),add('sprag_gear','crank','+x'),add(['starter_idler_a','starter_idler_b'],'case_left','+x')])
S("Fit the alternator and its cover","Degrease both tapers, fit the rotor on its key and tighten the nut to 100 N·m. Fit the water pump shaft. Screw the stator into the cover (M5, 8 N·m, thread-locker), then fit the cover, the water pump housing and the starter.",
  [add('rotor','crank','+x'),add('water_pump_shaft','case_left','+x'),add('stator','left_cover','-x'),add('left_cover','case_left','+x'),add('water_pump','case_left','+x'),add('starter','case_left','-x')])
S("Fit the sprocket and its guard","Press the oil seal into the output boss, lips inward. Slide the 15-tooth sprocket onto the output shaft and fit its circlip (not drawn). Seat the guard on its two bosses and tighten the two M6 screws to 12 N·m.",
  [add('out_seal','case_left','+x','press'),add('output_sprocket','output_shaft','+x'),add('sprocket_guard','case_left','+x'),add(['guard_screw_a','guard_screw_b'],'sprocket_guard','+x','screw')])
SIDE={'front':('-x','+x'),'rear':('+x','-x')}
for c,tdc in (('front','front top dead centre on its firing stroke'),('rear','rear top dead centre, 283 degrees of crank further on')):
    a=AX[c]; h=c+'_head'; sa,sb=SIDE[c]
    S("Time and fit the %s camshaft"%c,"Stand the engine upright and lock the crank at %s. Screw the sprocket to the camshaft, lay the camshaft into the chain loop with its marks level with the head face, and fit the two caps. Then fit the exhaust rocker on its two pins. The cap screws are not drawn."%tdc,
      [{"on":"case_right","up":"+z"},add(c+'_cam_sprocket',c+'_cam',sa,'screw'),add(c+'_cam',h,a['up']),add([c+'_cam_cap_a',c+'_cam_cap_b'],h,a['up']),add(c+'_rocker',h,a['up']),add(c+'_rocker_pin_a',c+'_rocker',sa),add(c+'_rocker_pin_b',c+'_rocker',sb)])
S("Fit the oil filter, unions and mount spacer","Stand the filter element on the raised seat in the tower on the front of the left case, then screw in the cap with its O-ring and tighten it to 25 N·m. That figure is assumed for this new cap: it is the torque in Aprilia's technical note 012-2006 for the original filter cover (documented, docs/reference/engine-reference-data.md section 7), carried across untested. Screw in the feed union (the short one, with its hexagon just outside the recess), the return union beside it (the long one, so that the two hexagons do not stand side by side) and the breather union on the sloping face behind the gearbox, with its hose led up and back, away from the rear exhaust pipe. Rest the spacer between the upper mount lugs; the frame bolt holds it.",
  [add('filter_element','case_left',FOUT),add('oil_filter','case_left',FOUT,'screw'),add('feed_union','case_right','-y','screw'),add('return_union','case_right','-y','screw'),add('breather_union','case_right',BNO,'screw'),add('mount_spacer','case_left','+z')])
S("Fit the valve covers, throttle bodies and injectors","Check the valve clearances first: inlet 0.07 to 0.12 mm, exhaust 0.17 to 0.22 mm, as the original. Oil the O-rings and push an injector into each throttle body's boss. Push a fuel cap over the top of each injector and screw it to the post beside it (M5, 5 N·m, assumed): the cap is what holds the injector in against the fuel pressure. Put an inlet sleeve between each head and its throttle body, with its smaller bore toward the head. Only the part of the sleeve in the gap is drawn: the spigots and clips that hold a real inlet rubber, and the fuel hose, are not drawn.",
  [add('front_cover','front_head',F),add('rear_cover','rear_head',R),add('front_inlet_sleeve','front_head',AX['front']['thr']),add('rear_inlet_sleeve','rear_head',AX['rear']['thr']),add('front_throttle','front_head',AX['front']['thr']),add('rear_throttle','rear_head',AX['rear']['thr']),
   add('front_injector','front_throttle',[-0.242,0.736,0.633]),add('rear_injector','rear_throttle',[0.242,-0.923,0.298]),
   add('front_fuel_cap','front_throttle',[-0.242,0.736,0.633]),add('rear_fuel_cap','rear_throttle',[0.242,-0.923,0.298]),
   add('front_fuel_cap_screw','front_fuel_cap',[-0.242,0.736,0.633],'screw'),add('rear_fuel_cap_screw','rear_fuel_cap',[0.242,-0.923,0.298],'screw')])
S("Leak-test the fuel system","Before the engine goes in the frame, connect the fuel hose to both caps and run the pump with the engine stopped until the system holds its working pressure, about 350 kPa (assumed; take the figure from the injector and regulator chosen). Look and feel round both injectors, both caps and every hose joint for five minutes. Any wetness means the joint is remade and the test repeated. Fuel that leaks here falls onto the rear cylinder and its exhaust.",[],show=["front_throttle","rear_throttle","front_injector","rear_injector","front_fuel_cap","rear_fuel_cap"])
S("Have it checked before any start","This is a draft. Before the engine is turned under power, someone qualified must check the design and the build, the oil system must be primed and shown to hold pressure, and the control unit's cut at {crank.rev_limit:0} rpm must be proven, since nothing in the engine itself limits its speed.",[],show=["case_left","case_right"])
tab={"title":"Build it","about":"Have the parts made, then assemble the engine","show":"build","format":"2.118",
 "before":[{"title":"Confirm the mounts on the bike","note":"The three frame mounts, the output shaft and the inlet and exhaust faces were measured from a scan of an SXV 550. Check each on the RXV 450 and correct the sizes marked PLACEHOLDER before any metal is cut. The installed attitude and the chain line are not yet settled."},
   {"title":"Have an engine designer check it","note":"This is a second-pass draft, not a proven engine. Oilways, cooling passages, seals, fasteners, chain guides, the selector mechanism and the balance of the crank still need designing and checking by someone qualified before anything is made or run."}],
 "buy":[{"name":"Cover, cam cap and clutch spring screws","note":"Not drawn"},
   {"name":"Gasket, O-ring and oil seal set","note":"Not drawn. Includes the barrel spigot O-rings and the oil pump housing seal"},
   {"name":"Cam chain guides and tensioners","note":"Not drawn","count":2},
   {"name":"Selector forks, shaft and detent","note":"Not drawn. Carried over from the original five-speed gearbox"},
   {"name":"Clutch springs","count":6},
   {"name":"Clips for the inlet sleeves","note":"Not drawn. Two for each sleeve, once its spigots are designed","count":4},
   {"name":"Fuel hose, 8 mm bore, rated for injection pressure, with clips, a pump and a pressure regulator","note":"Not drawn. One supply feeds both fuel caps"},
   {"name":"Clutch release mechanism and clutch hub nut with its lock washer","note":"Not drawn. Carried over from the original engine: release shaft and arm, pushrod and release bearing"},
   {"name":"O-rings for the oil filter cap and the two gallery joints","note":"Not drawn"},
   {"name":"Valve guides and seats","note":"Not drawn","count":8},
   {"name":"Engine mount bolts M10 x 1.25, 202 and 102 long, with nuts","note":"Reuse the bike's, with its swingarm shaft","count":2},
   {"name":"Engine control unit with a hard rev limit"},
   {"name":"Engine oil 10W-60, gearbox oil 75W-90, assembly lube, sealant and thread-locker"}],
 "tools":["Torque wrench and angle gauge","Piston ring compressor","Valve spring compressor","Heat gun, bearing press and drifts","Micrometers and bore gauge","Degree wheel and dial gauge for cam timing","Flywheel puller","Engine stand"],
 "making":[
  {"parts":["case_left.part","case_right.part"],"mark":False,"steps":[
    {"title":"Sand cast the two case halves","note":"A356 aluminium, with cores for the crank chamber, gearbox, side chests and the lightening pockets on the joint face. Walls are 5 mm nominal.","by":"mold","with":"pour","color":"#ff7a1a"},
    {"title":"Heat treat to T6","note":"Solution treat and age before finish machining."},
    {"title":"Machine the joint faces and bores","note":"Bolt the halves together to bore the main bearing, gearbox and lay shaft seats in line, then machine the decks, cover faces and mount bosses. Turn the groove for the rod bolt heads in each half's crank chamber: 62.5 mm radius, 14 mm wide, starting 3 mm from the joint face.","by":"mill","with":"machine"},
    {"title":"Drill the oilways and tap the threads","note":"Stud, guard, union, plug and joint screw threads as the model shows them. Spot-face the sixteen joint screw seats on the left half. Drill the clean and the dirty gallery from the joint face of each half. The pump's pressure drilling and the right main bearing's feed are each drilled from a boss on the front face of the right half and plugged. The left main bearing's feed is drilled down the middle of the open filter tower, and the filter's inlet port beside it. Tap the relief valve's seat from the floor of the clutch chest, and the breather union's seat on the sloping face behind the gearbox. Wash every drilling out and prove each one open.","by":"thread"}]},
  {"parts":["barrel.part"],"mark":False,"steps":[
    {"title":"Cast the barrels","note":"A356 aluminium, with a core for the water jacket.","by":"mold","with":"pour","color":"#ff7a1a"},
    {"title":"Heat treat to T6"},
    {"title":"Machine, bore and plate","note":"Machine the faces and spigot, bore and hone, then plate the bore.","by":"mill","with":"machine"}]},
  {"parts":["head.part"],"mark":False,"steps":[
    {"title":"Cast the heads","note":"A356 aluminium, with cores for the water jacket and ports. Each port core is two branches that join in a fork before the round face bore; blend the core joints by hand so that no ledge faces the flow.","by":"mold","with":"pour","color":"#ff7a1a"},
    {"title":"Heat treat to T6"},
    {"title":"Machine the faces, seats and bores","note":"Machine the chamber, valve seats, bucket bores and cam bearings. Line-bore the cam bearings with the caps on.","by":"mill","with":"machine"},
    {"title":"Tap the plug thread","by":"thread"}]},
  {"parts":["right_cover.part","left_cover.part","valve_cover.part","water_pump.part"],"mark":False,"steps":[
    {"title":"Die cast the covers","note":"For one-offs, mill them from billet instead.","by":"mold","with":"inject"},
    {"title":"Machine the gasket faces","by":"mill","with":"machine"},
    {"title":"Coat against corrosion","note":"Magnesium needs a conversion coat under the paint.","by":"coat","with":"spray"}]},
  {"parts":["crank.part"],"mark":False,"steps":[
    {"title":"Forge the crankshaft blank","note":"4340 steel, one piece."},
    {"title":"Turn the journals","by":"turn"},
    {"title":"Mill the webs and keyways","by":"mill","with":"machine"},
    {"title":"Drill and flow-test the oilways","note":"Drill a 5 mm hole from each main journal, on the side away from the pin and {crank.feed_x as length} from the centre plane, through the web into the crankpin under the middle of its rod, {crank.feed_rise as length} above the pin's centre. Drill a 4 mm cross hole through the pin to meet it, square to the throw. Nothing is plugged. Radius and polish every edge, wash the drillings out, and prove each by flowing oil from the journal to both ends of its cross hole.","by":"drill"},
    {"title":"Harden, grind and balance","note":"Nitride, then grind the {crank.main_d as length} mains and the {crank.pin_d as length} pin to the bearing maker's fit. Balance it against the weighed rods and pistons."}]},
  {"parts":["rod.part"],"mark":False,"steps":[
    {"title":"Forge the rods and caps","note":"4340 steel, {front_rod.length as length} between centres."},
    {"title":"Machine, ream and tap the bolt holes","note":"With cap and rod clamped together, ream each bolt hole 8.0 through the cap and 4 mm into the rod, then tap the rod M8 x 1 to the top of its shoulder. Drill the two 2.5 mm oil holes in the small end, 40 degrees either side of its top. Mill the 15 mm pocket and seat for each bolt head in the cap, with a 1.5 mm radius where pocket meets seat.","by":"mill","with":"machine"},
    {"title":"Bore the big end with the cap bolted on","by":"mill","with":"machine"},
    {"title":"Heat treat and shot peen"}]},
  {"parts":["piston.part"],"mark":False,"steps":[
    {"title":"Forge the pistons","note":"2618 aluminium."},
    {"title":"Turn the skirt and ring grooves","by":"turn","from":"+z"},
    {"title":"Mill the pin bore, circlip grooves and valve pockets","note":"A groove for a wire circlip goes at each end of the pin bore. All four pockets are cut square to their valve stems, {front_piston.valve_angle:0} degrees from the bore axis. The inlet floors are {front_piston.pocket_gap as length} below the closed valve face and the exhaust floors {front_piston.ex_pocket_gap as length}, measured along the stem.","by":"mill","with":"machine"},
    {"title":"Coat the skirt","by":"coat","with":"spray"}]},
  {"parts":["inlet_sleeve.part"],"mark":False,"steps":[
    {"title":"Mould the inlet sleeves","note":"Fuel-resistant rubber. The bore tapers from the throttle bore to the head's inlet bore. The spigots and clips that hold it are not designed yet."}]},
  {"parts":["camshaft.part"],"mark":False,"steps":[
    {"title":"Turn the camshaft blank","by":"turn"},
    {"title":"Harden and grind the lobes","note":"Grind the inlet and exhaust lobes to the outlines in the model, which now include the opening and closing ramps. The exhaust lobe is not symmetrical: its outline suits the 6 mm radius of the rocker pad. It is 6 mm wide, because its nose passes between the two inlet buckets. The valve clearances are not drawn in the model."}]}],
 "flexible":["front_chain","rear_chain","front_rod_shell","rear_rod_shell","front_pin","rear_pin","front_ex_a_spring","front_ex_b_spring","rear_ex_a_spring","rear_ex_b_spring","front_ring_top","front_ring_second","front_ring_oil","rear_ring_top","rear_ring_second","rear_ring_oil","front_gasket","rear_gasket","lay_circlip","front_clip_a","front_clip_b","rear_clip_a","rear_clip_b"],
 "steps":steps}
import re
ren=json.load(open('/home/claude/gen/rename.json')); ren['front_injector']='front.injector'; ren['rear_injector']='rear.injector'
def rn(n): return ren.get(n,n)
def rl(v): return [rn(x) for x in v] if isinstance(v,list) else rn(v)
for st in steps:
    for mv in st['moves']:
        if 'add' in mv: mv['add']=rl(mv['add'])
        if 'on' in mv: mv['on']=rn(mv['on'])
    if 'show' in st: st['show']=rl(st['show'])
tab['flexible']=rl(tab['flexible'])
txt=json.dumps(tab,ensure_ascii=False)
txt=re.sub(r'\{(\w+)\.', lambda m: '{'+rn(m.group(1))+'.', txt)
open('/home/claude/cad-54f0/project/build_it.tab.txt','w').write(txt)
allb=[l.split('"')[1] for l in open('/tmp/bodies.txt') if l.startswith('"')]
steps=json.loads(txt)['steps']
used=set()
for s in steps:
    for mv in s['moves']:
        for k in ('add','on'):
            v=mv.get(k)
            if k=='add' and v: used.update(v if isinstance(v,list) else [v])
used.add('crank_train.crank')
print('steps',len(steps),'missing:',[b for b in allb if b not in used],'unknown:',[u for u in used if u not in allb])
