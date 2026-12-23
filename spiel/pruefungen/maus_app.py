# Misst die Maus in der fertigen App. Bildschirm muss entsperrt sein. Wichtig: --test=DATEI mit Gleichheitszeichen,
# denn "--test DATEI" schaltet im App-Starter auf nachgeahmte Eingaben um. Waehrenddessen die Maus bewegen (maus_sender.py).
n=[0]; a=[0,0]
def lauf():
    n[0]+=1; i=n[0]
    if i==1: G.neues_spiel(); return 1.2
    if i==2: a[:]=[G.yaw,G.pitch]; print('BLICK bereit sim',SIM,'pause',G.pause,flush=True); return 5.
    print('BLICK Drehung',round(math.degrees(a[0]-G.yaw),1),'hoch',round(math.degrees(G.pitch-a[1]),1),'je 1000 Punkte erwartet',round(math.degrees(1.5*G.empf),1),'empf',G.empf,'pause',G.pause,'lebt',G.ich.lebt,flush=True); bpy.ops.wm.quit_blender()
bpy.app.timers.register(lauf,first_interval=2.)
