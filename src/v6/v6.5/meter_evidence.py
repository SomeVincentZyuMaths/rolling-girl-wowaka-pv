"""Independent check: read bass energy from the MP3 and the printed heights from decoded pixels."""
import argparse, json, os, subprocess as sp
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
def make(song,master,when,output,work):
    os.environ.setdefault('MPLCONFIGDIR',str(work/'mpl-cache'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    mono=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(song),'-ac','1','-ar','6000','-f','f32le','-']),'<f4')
    centers=np.geomspace(20.,21000.,152);step=np.log(centers[1]/centers[0]);c=centers[centers<=100.]
    raw=[]
    for f in c:
        n=8192 if f<70 else 2048;pos=round(when*6000)
        win=np.hanning(n);section=mono[pos-n//2:pos+n//2]
        bins=np.fft.rfftfreq(n,1/6000.);weights=np.maximum(0.,1.-abs(np.log(np.maximum(bins,.001)/f))/(1.4*step))
        spec=abs(np.fft.rfft(section*win))**2
        raw.append(10*np.log10(max(1e-14,(spec*weights).sum()*2./(n*(win**2).sum()))))
    raw=np.array(raw)
    img=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{when-.001:.8f}','-i',str(master),
        '-frames:v','1','-an','-pix_fmt','gray','-f','rawvideo','-']),'u1').reshape(1080,1920).astype(float)
    x=np.floor((24.+(np.arange(len(c))+.5)*(1232.*.382/152))*1.5).astype(int)
    h=[]
    for xx in x:
        bg=np.median(img[1015:1017,xx-1:xx+2])
        visible=abs(img[900:1012,xx]-bg)>66.
        gaps=np.flatnonzero(~visible[::-1])
        h.append((gaps[0] if len(gaps) else len(visible))/1.5)
    h=np.array(h);size=np.clip((h-1.5)/70.,0,1)*100.
    fp=Path('C:/Windows/Fonts/msyh.ttc')
    if fp.is_file():
        from matplotlib import font_manager
        font_manager.fontManager.addfont(str(fp));plt.rcParams['font.family']=FontProperties(fname=str(fp)).get_name()
    plt.rcParams['axes.unicode_minus']=False
    fig,ax=plt.subplots(2,1,figsize=(9.4,5.3),layout='constrained',sharex=True)
    fig.set_facecolor('#f3f2ef')
    for a in ax:
        a.set_facecolor('#f3f2ef');a.spines[['top','right']].set_visible(False);a.grid(axis='y',alpha=.20)
    ax[0].plot(c,raw,color='#216963',marker='.',lw=1.7)
    ax[0].set_ylabel('原音频带能量  /  dBFS');ax[0].set_title('同一时刻，同一段低音：原音测量与 V6.5 屏幕读数',loc='left',fontsize=17)
    ax[1].bar(c,size,width=c*.032,color='#263032');ax[1].set_ylim(0,102);ax[1].set_ylabel('成片实际柱高  /  %')
    ax[1].set_xscale('log')
    from matplotlib.ticker import NullFormatter
    ax[1].xaxis.set_minor_formatter(NullFormatter())
    ticks=[20,25,32,40,50,63,80,100];ax[1].set_xticks(ticks,[str(a) for a in ticks]);ax[1].set_xlabel('频率  /  Hz')
    fig.suptitle(f'ROLLING GIRL     /     V6.5     /     {int(when)//60:02}:{when%60:05.2f}',x=.075,ha='left',fontsize=10,color='#3c6260')
    fig.savefig(output,dpi=155);plt.close(fig)
    print('frequency_Hz,raw_band_dBFS,screen_height_percent:',[(round(c[j],1),round(raw[j],1),round(size[j],1)) for j in (0,6,12,20,26,32)],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('song',type=Path);p.add_argument('master',type=Path)
    p.add_argument('out',type=Path);p.add_argument('work',type=Path);p.add_argument('--at',type=float,default=147.)
    a=p.parse_args();make(a.song,a.master,a.at,a.out,a.work)
