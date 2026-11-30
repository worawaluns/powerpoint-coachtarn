import subprocess
S='../meta-open-sound/corpora/oculus-audio-pack/ogg/'
# (time_new, id, volume, max_len)
CUES=[(4.98,'WHSH_WhooshSmall_OS_01',.22,1),(7.60,'WHSH_WhooshSmall_OS_01',.2,1),(11.19,'WHSH_WhooshSmall_OS_01',.22,1),
(11.25,'WATRLap_WaterLapping_LOOP_01',.18,3.3),(17.82,'WHSH_WhooshSmall_OS_01',.2,1),(23.92,'WHSH_WhooshMedium_OS_01',.22,1.2),
(24.05,'PAPRHndl_BookPageTurns_OS_01',.45,1.6),(26.8,'WHSH_WhooshSmall_OS_01',.2,1),(29.13,'WHSH_WhooshSmall_OS_01',.2,1),
(19.22,'WHSH_WhooshSmall_OS_01',.15,1),(34.42,'OBJBook_BookOpen_OS_01',.4,1.5),(37.57,'WHSH_WhooshSmall_OS_01',.2,1),
(38.43,'PAPRHndl_BookPageTurns_OS_01',.35,1.0),(40.96,'OBJBook_BookOpen_OS_01',.3,1.5),(46.23,'WHSH_WhooshSmall_OS_01',.18,1),
(49.24,'WHSH_WhooshSmall_OS_01',.18,1),(53.75,'WHSH_WhooshMedium_OS_01',.22,1.2),(57.06,'WATRBubl_WaterBubbles_LOOP_01',.14,2.0),
(59.46,'WHSH_WhooshSmall_OS_01',.2,1),(61.24,'OBJBook_BookOpen_OS_01',.35,1.5),(64.98,'WHSH_WhooshMedium_OS_01',.3,1.2),
(65.69,'PAPRImpt_PaperBallDrop_OS_01',.55,1.0),(65.66,'WHSH_WhooshSmall_OS_01',.3,1)]
inp=['-i','voice_tight.wav','-i','snd/music.wav','-i',S+'AMBHome_RoomTone_LOOP_01.ogg']
for c in CUES: inp+=['-i',S+c[1]+'.ogg']
f=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=1.5,asplit=2[v][vsc]',
   "[1:a]volume=eval=frame:volume='1.0-0.32*between(t\\,23.5\\,54)-0.3*between(t\\,61.0\\,65.3)+0.3*gte(t\\,65.3)'[mraw]",'[mraw][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=1100:makeup=1[m]',
   '[2:a]aloop=loop=-1:size=2e9,atrim=0:71.2,volume=0.10[rt]']
labs=['[v]','[m]','[rt]']
for i,(t,_,vol,ln) in enumerate(CUES):
    d=int(t*1000); f.append(f'[{i+3}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{ln},afade=t=out:st={max(0,ln-0.3)}:d=0.3,volume={vol},adelay={d}|{d}[s{i}]'); labs.append(f'[s{i}]')
f.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,volume=1.22,alimiter=limit=0.93,atrim=0:71.1[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(f),'-map','[out]','-ar','48000','snd/mix.wav'],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','snd/mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
print(r[r.rfind('Summary'):][:500])
