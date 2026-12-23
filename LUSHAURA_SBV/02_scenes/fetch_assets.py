"""원본 에셋을 00_src/ 로 내려받는다 (읽기 전용 사본). 있으면 건너뜀."""
import subprocess, pathlib
R=pathlib.Path(__file__).resolve().parents[1]/'00_src'
A='''meishi/front_unkaku.png 1VdLjuv_3XbRvD6q_eTXRGhRQWuEaqDsz
meishi/front_songhak.png 11QDAbjhXRYLDAvCcEZnRjWk10Wx6fIYS
meishi/front_sipjangsaeng.png 1Wn_2_eM9PS2LAOWG0Upsf4L0blWtYxUu
meishi/main_unkaku_34.png 1sZi7_Bp2AnZS-QEcWRJWtl3L7kHpmS-z
meishi/open.png 1ikRdFGw3zCx5LZmeythZXycXHH-u_V5T
meishi/ref_thickness.jpg 1WMRrqsrghG21W1KJCv-KFQsgst1yd39G
mirror/01_N_maehwa.png 1io-mtq1wMCVbYAjVOV62-KT3CSjbPVSD
mirror/02_N_kkotnabi.png 1UzMLKMCuW4lJfGuj6UWLKH0ul1oe6Avq
mirror/03_N_chochungdo.png 1stxLT-oz4EnfrbrrGpgTstgu9CRXPCWx
mirror/04_K_nabi_white.png 1F476E3X2OdsyPveloFoRgvSQ26o_jDKB
mirror/05_K_mokdan_white.png 1C-K4DzIpEhkCDVLUFNnXqK3lc2oVwljc
mirror/open_mirror.jpg 19_1o7R_H-sDclh-Akg_uvBzHCWLDpJor
mirror/five_patterns.png 1wrn_uyNfbJWNfI40xNsmENfOV_npnT6c
mirror/ref_hinge_side.jpg 1ubSp2A0Ip-ThlMpT6tFTX0JqwHMML1tN
card/3_yong.png 1xhyhtAn8skeLuSArLYB8UN3-OpLgc3TQ
card/1_yong.png 1oPp_6gc-uNWftS1h0jD7LfBwQ08IS8wP
card/4_howto.png 18DDS8U37rmkC-CTT0AiGeaQEWsZBa41d
card/3_songhak.png 14sc_N5T5O9tIXneUfJyPu9iFnutzdCLN
jbox/1_nabi_closed.png 1Se8hYrLEEYm5p6RnILqY9WfIjUtEmk_g
jbox/2_nabi_open.png 1k0WqudfA9T1WRRRiv36vKlf3jqpSYMjX
jbox/3_nabi_front.png 13SB6eWERgY8Ij6HbiRCdhOzyfr2vpPLl
jbox/s1_nabi_nukki.png 1Pe3cmY9Amu69NniyJZUiZYYuwPKV0NSj
jbox/mini_1_hak.png 1SOr9UINgJo12g0F45LD27IAe0vmn3A3b
jbox/mini_songhak1.png 1I2qgvpwLc3JqVmqooFbhTmpggxUr9WGZ
jbox/mini_1_mokdan.png 1uOSw_3cfd5ItPxr-Z_zi4qj584sDxiTN
jbox/mini_2_hak_top.png 1qa0RW7ViJuid1_UwWZcMZCsRbY-4HWA3
jbox/mini_2_songhak_top.png 1qO32CP5tBAb9WaHQJDDhdyYbrWThSk6K
jbox/mini_2_mokdan_top.png 1xH8NyGkqlXNLypi2ZVB_oV9Tkcwq8CUI
pen/2_yong.png 1LKUddF_IZXGt2aMeEwG5Gv7h6yX5isNN
pen/3_yong.png 12SfjTWDcFK5rKmuH7-U5Dr73XxlhRfOW
pen/1_yong.png 1NMoF337ZDqMjEHWpIAfzVKi7jdVKEJkk
pen/2_kkothak.png 1sqTc9A6kT9cHN8lvhqUGWbwLFEsfdjrU
pen/2_maehwa_white.png 10XO5_5HkhCD3b4h0DxNnEFengU_n45eL
pen/2_maehwa_red.png 1u-oxTWu2pPK-0ywLaV2nG___8upEi-eN
pen/ref_inhand.gif 1o0pHqN6vDUYxtoQsARso1woC48wBNZDs
pen/ref_case_open.png 1B5BAVAkdEihVYXMoI-5YcK9ecSf4y50T'''
# 공개 링크가 없는 파일: 직접 내려받아 00_src/meishi 에 둔다 (구름학_1000x1000_투명.png, 송학_1000x1000_투명.png)
PRIVATE={'meishi/real_unkaku.png':'10ven7kiyLh0ASeezlyj8b4CI9gAXByH2','meishi/real_songhak.png':'1naozkd-WkZkElH0U5vOw9bv6B_6CsNqB'}
for p,i in PRIVATE.items():
    if not (R/p).exists(): print('직접 받아야 함:',p,i)
for l in A.splitlines():
    p,i=l.split(); f=R/p; f.parent.mkdir(parents=True,exist_ok=True)
    if f.exists(): continue
    subprocess.run(['curl','-sSL','--fail','-o',str(f),f'https://drive.google.com/uc?export=download&id={i}'],check=True)
