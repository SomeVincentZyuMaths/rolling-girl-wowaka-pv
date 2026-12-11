const fs=require('fs'),p=require('path'),cp=require('child_process'),root=p.resolve(__dirname,'../..'),out=p.join(root,'output','v1');
const lrc=fs.readdirSync(p.join(root,'lyric')).find(x=>x.endsWith('.trilingual.lrc')),audio=fs.readdirSync(p.join(root,'music')).find(x=>/\.(mp3|flac|m4a)$/i.test(x));
if(!lrc||!audio)throw Error('Missing audio or trilingual LRC');
const rows=new Map();for(const line of fs.readFileSync(p.join(root,'lyric',lrc),'utf8').split(/\r?\n/)){const m=line.match(/^\[(\d+):(\d+(?:\.\d+)?)\](.+)$/);if(m){let t=+m[1]*60+(+m[2]);if(!rows.has(t))rows.set(t,[]);rows.get(t).push(m[3].replace(/[\u200b\ufeff{}\\]/g,''));}}
const lyrics=[...rows].map(([t,v])=>({t,j:v[0],z:v[2]||''})),dur=+(process.env.PV_DURATION||189.9);fs.mkdirSync(out,{recursive:true});
function ts(v){v=Math.max(0,Math.round(v*100));const h=Math.floor(v/360000);v%=360000;const m=Math.floor(v/6000);v%=6000;return h+':'+('0'+m).slice(-2)+':'+('0'+Math.floor(v/100)).slice(-2)+'.'+('0'+v%100).slice(-2)}
const es=[];function ev(n,a,b,s){if(a<dur&&b>0)es.push('Dialogue: '+n+','+ts(a)+','+ts(Math.min(b,dur))+',Default,,0,0,0,,'+s)}
const rect=(x,y,w,h)=>'m '+x+' '+y+' l '+(x+w)+' '+y+' '+(x+w)+' '+(y+h)+' '+x+' '+(y+h),red='&H3D37F5&',white='&HF3F1EF&',gray='&H999399&';
ev(1,0,dur,'{\\an7\\pos(0,0)\\bord0\\1c'+red+'\\p1}'+rect(0,0,23,720));
ev(1,0,dur,'{\\an7\\pos(0,0)\\bord0\\1c&H303035&\\p1}'+rect(72,86,1136,2)+' '+rect(72,640,1136,2));
ev(2,0,dur,'{\\an7\\pos(78,42)\\fnArial\\fs19\\b1\\fsp3\\1c'+white+'}WOWAKA  /  UNHAPPY REFRAIN');
ev(2,0,dur,'{\\an9\\pos(1205,42)\\fnArial\\fs17\\fsp2\\1c'+gray+'}TRACK 01  //  03:09');
ev(2,0,dur,'{\\an1\\pos(78,676)\\fnArial\\fs16\\fsp3\\1c'+gray+'}ROLLING GIRL  /  LYRIC VISUAL');
ev(2,0,dur,'{\\an3\\pos(1203,676)\\fnArial\\fs16\\fsp2\\1c'+gray+'}VOCAL  HATSUNE MIKU');
const ring='m -135 -135 l 135 -135 135 135 -135 135 m -126 -126 l -126 126 126 126 126 -126';
for(let t=0;t<dur;t+=2.5){let a=Math.floor(t/2.5)*71%360;ev(1,t,t+2.5,'{\\an5\\pos(1010,365)\\bord0\\1c'+red+'\\alpha&HC9&\\frz'+a+'\\t(0,2500,\\frz'+(a+92)+')\\p1}'+ring);ev(1,t,t+2.5,'{\\an5\\pos(1010,365)\\bord0\\1c'+white+'\\alpha&HE8&\\frz'+(-a)+'\\t(0,2500,\\frz'+(-a-45)+')\\fscx155\\fscy155\\p1}'+ring)}
for(let t=0;t<Math.min(dur,183);t+=.62){let n=Math.floor(t/.62);ev(1,t,t+.16,'{\\an7\\pos('+(890+n*31%170)+','+(120+n*83%480)+')\\bord0\\1c'+(n%3?red:white)+'\\alpha&HAA&\\p1}'+rect(0,0,60+n*67%270,3+n%3*2))}
ev(3,0,28.9,'{\\an7\\pos(78,158)\\fnArial\\b1\\fs23\\fsp6\\1c'+red+'\\fad(400,500)}01 / WOWAKA');
ev(3,0,28.9,'{\\an7\\move(70,226,92,226,0,1200)\\fnArial\\b1\\fs116\\fsp-3\\1c'+white+'\\fad(450,550)}ROLLING');
ev(3,0,28.9,'{\\an7\\move(96,330,72,330,0,1400)\\fnArial\\b1\\fs116\\fsp-3\\1c'+red+'\\fad(600,550)}GIRL');
ev(3,0,28.9,'{\\an7\\pos(80,482)\\fnMicrosoft YaHei\\fs24\\1c'+white+'\\fad(800,500)}ローリンガール  /  wowaka feat. 初音ミク');
ev(3,0,28.9,'{\\an7\\pos(81,545)\\fnArial\\fs17\\fsp4\\1c'+gray+'\\fad(1000,500)}ONE MORE TIME  /  ONE MORE TIME');
for(let i=0;i<lyrics.length;i++){let l=lyrics[i],end=Math.min(i+1<lyrics.length?lyrics[i+1].t:dur,dur);if(end<=l.t)continue;let f=Math.max(28,Math.round(63*Math.min(1,22/Math.max(1,l.j.length)))),z=Math.max(18,Math.min(30,Math.round(30*33/Math.max(33,l.z.length)))),section=l.t>=167?'FINAL REFRAIN':l.t>=147?'SECOND REFRAIN':l.t>=108?'VERSE 02':l.t>=78?'FIRST REFRAIN':'VERSE 01';
ev(3,l.t,end,'{\\an7\\pos(80,145)\\fnArial\\b1\\fs19\\fsp4\\1c'+red+'\\fad(100,120)}'+section+'  /  '+('0'+(i+1)).slice(-2));
ev(2,l.t,end,'{\\an7\\move(96,233,79,233,0,220)\\fnMicrosoft YaHei\\b1\\fs'+f+'\\1c'+red+'\\alpha&H99&\\fad(60,120)}'+l.j);
ev(4,l.t,end,'{\\an7\\move(53,223,77,223,0,240)\\fnMicrosoft YaHei\\b1\\fs'+f+'\\1c'+white+'\\fad(70,130)}'+l.j);
ev(4,l.t,end,'{\\an7\\move(93,342,79,342,80,350)\\fnMicrosoft YaHei\\fs'+z+'\\1c&HCCC6C8&\\fad(140,120)}'+l.z);
ev(3,l.t,end,'{\\an7\\pos(80,416)\\bord0\\1c'+red+'\\p1\\fad(100,100)}'+rect(0,0,Math.min(700,Math.max(100,(end-l.t)*65)),4))}
ev(5,184,dur,'{\\an5\\pos(640,536)\\fnArial\\fs19\\fsp6\\1c'+white+'\\fad(1000,700)}WOWAKA  /  2009');
const header='[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\nScaledBorderAndShadow: yes\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Microsoft YaHei,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n';
fs.writeFileSync(p.join(out,'pv.ass'),header+es.join('\n')+'\n');
const a=['-y','-f','lavfi','-i','color=c=0x171519:s=1280x720:r=30','-i',p.join('music',audio),'-t',String(dur),'-vf','ass=output/v1/pv.ass','-c:v','libx264','-preset',process.env.PV_PRESET||'veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','output/v1/rolling-girl-pv.mp4'];console.log('Rendering '+dur+'s; '+lyrics.length+' lyric lines');const r=cp.spawnSync('ffmpeg',a,{cwd:root,stdio:'inherit'});if(r.error)throw r.error;if(r.status!==0)process.exit(r.status||1);
