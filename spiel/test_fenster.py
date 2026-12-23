"""Wird von spiel.py --test geladen: spielt mit echten Fensterereignissen (window.event_simulate) und schreibt Bilder und Messwerte."""
WIN=bpy.context.window_manager.windows[0]; AUSG=os.environ.get('SHOTS','/tmp'); POS=[WIN.width//2,WIN.height//2]; ERG=[]
def ev(t,v='PRESS',**k): WIN.event_simulate(type=t,value=v,x=POS[0],y=POS[1],**k)
def tipp(t):
    if t=='RET' and G.start and G.men.seite=='haupt': G.frisch(); G.weiter(); return         # das Menue selbst prueft test_menue
    ev(t); ev(t,'RELEASE')
def maus(dx,dy=0): POS[0]+=dx; POS[1]+=dy; WIN.event_simulate(type='MOUSEMOVE',value='NOTHING',x=POS[0],y=POS[1])
def foto(n):
    a=WIN.screen.areas[0]
    with bpy.context.temp_override(window=WIN,area=a): bpy.ops.screen.screenshot(filepath=f'{AUSG}/{n}.png')
def fps():
    z=[d for d,_ in G.zeiten[-120:]]; c=[q for _,q in G.zeiten[-120:]]; z.sort(); return f'{len(z)/sum(z):.0f} B/s, schlechtestes Zwanzigstel {1/z[int(len(z)*.95)]:.0f}, Python {1000*sum(c)/len(c):.1f} ms'
def pr(n,ok,i=''): ERG.append(ok); print(('ok  ' if ok else 'FEHL'),n,i,flush=True)
def setze(x,y,z,yaw,pitch=0): f=G.ich; f.x,f.y,f.z=x,y,z; f.vx=f.vy=f.vz=0; G.yaw,G.pitch=yaw,pitch; f.hp=f.hpmax; f.boden=True; G.alt[f.nr]=(x,y,z,f.h); G.kz=z
exec(compile(open(os.environ['ABLAUF']).read(),'ablauf','exec'),globals())
if os.environ.get('KARTE'): G.karte_waehlen(os.environ['KARTE'])                              # Pruefung auf einer bestimmten Karte
IT=ablauf()
def weiter():
    t=time.perf_counter()
    try: d=next(IT); return d+time.perf_counter()-t                                          # Blender zaehlt ab dem Aufruf: Fotos wuerden sonst die Wartezeit auffressen
    except StopIteration: print('TEST',('ALLES OK' if all(ERG) else 'FEHLER'),len(ERG)); G.aus=True; return None
    except Exception:
        import traceback; traceback.print_exc(); G.aus=True; return None
bpy.app.timers.register(weiter,first_interval=1.)
