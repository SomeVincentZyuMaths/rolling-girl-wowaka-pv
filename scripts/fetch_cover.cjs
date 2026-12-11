'use strict';
// The V2 matte is registered to the unscaled album jacket for this track.
const { fetchSong } = require('./netease_fetch.cjs');
const { mkdir, readFile, writeFile, rename, unlink } = require('node:fs/promises');
const { join } = require('node:path');
const { randomUUID } = require('node:crypto');

async function main() {
  const song = await fetchSong(22699098);
  const album = song.al || song.album;
  if (!album || !album.picUrl) throw new Error('歌曲详情未返回专辑封面');
  const url = new URL(album.picUrl);
  url.protocol = 'https:';
  const response = await fetch(url, { headers: { Referer: 'https://music.163.com/' } });
  if (!response.ok) throw new Error('封面下载失败，HTTP ' + response.status);
  const jpg = Buffer.from(await response.arrayBuffer());
  if (jpg[0] !== 0xff || jpg[1] !== 0xd8 || jpg.length < 4096) throw new Error('封面不是有效的 JPEG');
  const folder = join(__dirname, '..', 'cover');
  const destination = join(folder, 'unhappy-refrain.jpg');
  await mkdir(folder, { recursive: true });
  const existing = await readFile(destination).catch(e => {
    if (e.code !== 'ENOENT') throw e;
    return null;
  });
  if (!existing || !existing.equals(jpg)) {
    const partial = join(folder, '.cover-' + randomUUID() + '.part');
    try {
      await writeFile(partial, jpg, { flag: 'wx' });
      await rename(partial, destination);
    } finally {
      await unlink(partial).catch(e => { if (e.code !== 'ENOENT') throw e; });
    }
  }
  console.log(album.name + ' · ' + jpg.length + ' bytes · ' + destination);
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
