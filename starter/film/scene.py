"""The sample scene: two people, one balloon full of flour, four shots. Copy its patterns.
bash b.sh scene.py OUT SCALE% SAMPLES what [keep]     what = mid | mid3:p1,p2 | all | all:p3 | 12,13,14        (go.sh has the usual ones)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
# ================================================================== the place, the people, the things
park()
lightset("day", *DAY), lightset("sunset", *SUNSET)                       # one light for each scene, never changed in the middle of one
boy_, girl_ = boy(), girl()
puff = Puffs(puffmat("powder", "#EEF3FF"), 5)
bang = Bang(puff)
DEF = []                                                                 # flying flour
def spr(*a, **k):
    d = spray(*a, **k)
    DEF.append((d.o, d.at))
BALLOON = pivot("balloon", (0, 0, 0))
bg = Bag()
bg.add(ball(.66, 32, .02, 2, squash=(1, 1, 1.12)), surf("#D83A4A", "paint", rough=.25, worn="#D83A4A")), bg.add(cone(.12, .05, .16, 12), surf("#D83A4A", "paint", worn="#D83A4A"), M((0, 0, -.84)))
bg.obj("balloonm", BALLOON)
BALLOON["mover"] = 1
CAP = pivot("cap", (0, 0, 1.98), boy_.neck)                              # the lump of flour on his hair
Bag().add(ball(.74, 20, .10, 3, squash=(1.25, 1.15, .55)), surf("#F6F2EA", "fleece", k=.8)).obj("capm", CAP)
CAP["mover"] = 1
# ================================================================== p1: he gets it. ONE balloon, both hands on it for a moment
L_, D_ = dict(x=1.95, y=0, yaw=-26), dict(x=-1.95, y=0, yaw=26)          # 3.9 apart, turned to each other
MEET = Vector((0, -1.75, 3.5))
a, b = SHOT["p1"]
DM = alive([(a, dict(D_, bend=2, La=-40, nod=0), "io"), (HAND, dict(D_, bend=6, nod=4), "io"), (b, dict(D_, bend=0, La=-10, Lo=14, turn=-10), "io")], 3)
LM = alive([(a, dict(L_, nod=-2), "io"), (HAND, dict(L_, bend=5, nod=8), "io"), (b, dict(L_, bend=1, Ra=-66, nod=12), "io")], 8)
DM = reach_(girl_, DM, "L", MEET, ramp((a, .5), (HAND - .06, 1), (HAND + .14, 1), (HAND + .36, 0)))
LM = reach_(boy_, LM, "R", MEET, ramp((a + .06, .1), (HAND - .06, 1), (HAND + .20, 1), (HAND + .50, 0)))
BALL_AT = {"p1": handover(girl_, DM, "L", boy_, LM, "R", HAND)}
shot("p1", {girl_: (DM, [(0, "grin")]), boy_: (LM, faces((0, "calm"), (HAND, "wow"), (HAND + .5, "smile")))},
     cam_([(a, (.8, -17.5, 4.8), (0, 0, 4.0), 1, 40, "io"), (b, (-.4, -16.2, 4.5), (.1, 0, 4.0), 0, 40, "io")]), "day")
# ================================================================== p2: the line is his, so the picture is his. Low camera
a, b = SHOT["p2"]
LM2 = alive([(a, dict(L_, yaw=0, Ra=-74, Ro=-16, nod=14), "io"), (a + .45, dict(L_, yaw=0, bend=5, Ra=-78, Ro=-18, nod=20), "io"), (b, dict(L_, yaw=0, Ra=-72, Ro=-14, nod=2, turn=-14), "io")], 8)
BALL_AT["p2"] = lambda t: glove(boy_, LM2(t), "R")
shot("p2", {boy_: (LM2, faces((0, "down"), *talkf("a2")))},
     cam_([(a, (1.6, -11.2, 2.9), (1.95, 0, 4.5), 0, 40, "io"), (b, (1.7, -10.0, 2.7), (1.95, 0, 4.6), 0, 40, "io")]), "day")
# ================================================================== p3: she does something TO him, and it lands on him at once
a, b = SHOT["p3"]
HOLD = dict(L_, Ra=-76, Ro=-4)
LM3 = alive([(a, dict(HOLD, nod=6, turn=-20), "io"), (BURST, dict(HOLD, nod=8, turn=-20), "io"), (BURST + .10, dict(L_, bend=-12, nod=-14, Ra=-40, Ro=30, La=-30, Lo=40, y=.35), "out"), (LUMP, dict(L_, bend=-3, nod=0, y=.35), "io"),
             (LUMP + .08, dict(L_, bend=2, nod=9, y=.35, squash=.95), "out"), (LUMP + .3, dict(L_, nod=0, y=.35), "io"), (b, dict(L_, nod=-4, y=.35), "io")], 8)
BALL_AT["p3"] = lambda t: glove(boy_, LM3(min(t, BURST)), "R")
DM3 = alive([(a, dict(D_, La=-30), "io"), (BURST - .28, dict(D_, La=-20, bend=-5, twist=-10), "io"), (BURST, dict(D_, bend=9, twist=8), "in2"), (BURST + .3, dict(D_, La=-14, Lo=20, bend=-4), "io"), (b, dict(D_, La=-14, Lo=16, bend=6, nod=6), "io")], 3)
DM3 = reach_(girl_, DM3, "L", BALL_AT["p3"], ramp((BURST - .16, 0), (BURST, 1), (BURST + .08, 1), (BURST + .34, 0)))
P = Vector(BALL_AT["p3"](BURST))
DEF += bang.at(BURST, P, .9, lumps=46, up=(3, 10), seed=4, lsize=.13)
spr("onhair", 50, (1.95, .3, 6.7), .5, (1, 4), (.5, 3), .07, LUMP, 77)
shot("p3", {girl_: (DM3, faces((0, "sly"), *talkf("a3"), (BURST + .1, "laugho"))), boy_: (LM3, faces((0, "calm"), (BURST, "blink"), (BURST + .2, "wow"), (LUMP, "blink"), (LUMP + .12, "deadpan")))},
     cam_([(a, (-.6, -15.6, 4.7), (0, 0, 4.2), 0, 40, "io"), (b, (.4, -14.4, 4.7), (.2, 0, 4.4), 0, 40, "io")], jolts=((BURST, .35),)), "day")
# ================================================================== p4: end on something being done, very close
a, b = SHOT["p4"]
LM4 = alive([(a, dict(L_, yaw=0, nod=6), "io"), (a + .30, dict(L_, yaw=0, bend=4, nod=-6, La=-20, Ra=-20), "io"), (b, dict(L_, yaw=0, bend=16, y=-1.1, nod=-16, La=-30, Ra=-30), "in2")], 8)
shot("p4", {boy_: (LM4, faces((0, "deadpan"), *talkf("a4", "laugho", "grin")))},
     cam_([(a, (1.7, -9.6, 3.0), (1.95, 0, 5.2), 2, 42, "io"), (b, (1.95, -7.0, 3.6), (1.95, -.8, 5.3), 0, 42, "io")]), "day")                          # a NEW scene later in the day would say "sunset" here


# ================================================================== every picture
def extra(t, n):
    """Things that move by themselves (called twice a picture, for the blur)."""
    puff.pose(t), bang.pose(t, cam.location)
    BALLOON.location = BALL_AT[n](t) if n in BALL_AT else HIDE
    BALLOON.rotation_euler = (.10 * math.sin(t * 5), .08 * math.sin(t * 4.1), t * .4)          # it wobbles
    z = 1.98 + (max(0, LUMP - t) * 13 if n == "p3" else 0)               # it falls straight onto him
    CAP.location, CAP.scale = (0, 0, z), (1, 1, 1 if t < LUMP else 1 - .35 * math.exp(-(t - LUMP) * 9) * math.cos((t - LUMP) * 24))


def once(t, n):
    """What shows in this shot. Say it for every prop, in every shot: a prop left on from another shot is the commonest mistake."""
    puff.look(t), bang.look(t), lumps_only_in_their_shot(F, SHOTS[n], puff.L)
    show(BALLOON, n in ("p1", "p2") or n == "p3" and t < BURST)
    show(CAP, n == "p4" or n == "p3" and t > BURST + .1)
    for p in (boy_, girl_):
        if p not in SHOTS[n].acts:
            show(p.root, False)


F, ORDER = film(extra, once, DEF)
if __name__ == "__main__":
    main(F, ORDER)
