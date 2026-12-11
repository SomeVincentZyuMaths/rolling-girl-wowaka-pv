"""Fetch the credited MIDI or the optional reference film; raw media stays outside Git."""
import argparse, hashlib, os, shutil, subprocess, tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PAGE = 'https://www.mediafire.com/?bqyvmmekzdb17nx'
BV = 'https://www.bilibili.com/video/BV1WeZzYKEkQ/'
SHA = 'e64704fa8ce673513fd89d07ae6badde8434d8f5b2ead254415beb861ac116ef'

class Landing(HTMLParser):
    href = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag=='a' and a.get('id')=='downloadButton':
            self.href = a.get('href')

def grab(url):
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40) as res:
        return res.read(2_000_000)

def midi():
    dest=ROOT/'midi/rollinggirl.mid'
    if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==SHA:return dest
    data=grab(PAGE)
    if not data.startswith(b'MThd'):
        p=Landing();p.feed(data.decode('utf8','replace'))
        if not p.href:raise SystemExit(f'Open the source link manually: {PAGE}')
        url=urljoin(PAGE,p.href);host=urlparse(url)
        if host.scheme!='https' or not (host.hostname or '').endswith('.mediafire.com'):raise ValueError('Unexpected download host')
        data=grab(url)
    if hashlib.sha256(data).hexdigest()!=SHA:raise ValueError('MIDI checksum mismatch; original file left intact')
    dest.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False,suffix='.part') as f:f.write(data)
    os.replace(f.name,dest);return dest

def video():
    folder=ROOT/'video';folder.mkdir(exist_ok=True)
    cmd=['yt-dlp'] if shutil.which('yt-dlp') else ['uvx','--from','yt-dlp','yt-dlp']
    subprocess.run(cmd+['--no-playlist','--no-overwrites','--merge-output-format','mp4','-P',str(folder),
                        '-o','%(id)s.%(ext)s',BV],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('asset',choices=['midi','video']);a=p.parse_args()
    if a.asset=='midi':print(midi())
    else:video()
