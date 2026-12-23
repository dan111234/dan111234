"""프레임 + 자막 + 소리 -> MP4. python3 assemble.py meishi A 960x540 프레임폴더 훅B폴더 out.mp4 [비트레이트]"""
import sys,subprocess,re,cv2,numpy as np,pathlib,tempfile
import audio,captions
prod,hook,res,src,srcB,out=sys.argv[1:7]; br=sys.argv[7] if len(sys.argv)>7 else '6M'; w,h=map(int,res.split('x')); H=pathlib.Path(__file__).parent
tmp=pathlib.Path(tempfile.mkdtemp()); wav=tmp/'a.wav'; audio.main(prod,hook,str(wav))
r=subprocess.run(['ffmpeg','-hide_banner','-i',wav,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
af=f'volume={-20-I:.2f}dB,alimiter=limit=0.6:level=false'
sil=str(out).replace('.mp4','_silent.mp4')
enc=['-c:v','libx264','-profile:v','main','-pix_fmt','yuv420p','-preset','slow','-b:v',br,'-minrate',br,'-maxrate',br,'-bufsize',br,'-x264-params','nal-hrd=cbr:force-cfr=1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','48','-movflags','+faststart']
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-',*enc,'-an',sil],stdin=subprocess.PIPE)
rng=np.random.default_rng(1)
for f in range(360):
    im=cv2.imread(str(pathlib.Path(srcB if hook=='B' and f<captions.HOOK[prod] else src)/f'{f:04d}.png'),-1); assert im is not None,f
    im=im[:,:,::-1].astype(np.float32)/(65535 if im.dtype==np.uint16 else 255); assert im.shape[:2]==(h,w),im.shape
    im=captions.overlay(im,prod,f,hook); im=im*255+rng.random((h,w,1),dtype=np.float32)   # 어두운 그라데이션 줄무늬를 막는 디더
    p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
p.stdin.close(); assert p.wait()==0
subprocess.run(['ffmpeg','-v','error','-y','-i',sil,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t','15','-movflags','+faststart',out],check=True); print(out)
