"""PC에서 돌릴 렌더 묶음을 만든다. python3 make_kit.py -> 04_final/LUSHAURA_render_kit.zip"""
import zipfile,pathlib,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1]; S=R/'02_scenes'; subprocess.run([sys.executable,str(S/'captions.py'),'masks'],check=True); o=R/'04_final/LUSHAURA_render_kit.zip'
F=[S/f'{n}.py' for n in 'lush meishi mirror card jbox pen captions audio assemble overlap qa render_final'.split()]+sorted((S/'fonts').iterdir())+sorted((S/'capmask').iterdir())+sorted(p for p in (R/'01_textures').rglob('*') if p.is_file())
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
    for p in F: z.write(p,p.relative_to(R).as_posix())
    for p in (S/'kit').iterdir(): z.write(p,p.name)
    for d in ('03_frames/','04_final/','05_qa/'): z.writestr(d,'')
print(o,f'{o.stat().st_size/1e6:.0f}MB',len(F))
