# normalise a new SFX file the same way as 4 Dec v2/sfxn: trim head silence (-55 dB), active-part RMS ~ -16 dBFS, peak <= -1 dBFS, fade in 4 ms / out 12 ms, 48 kHz stereo wav
import subprocess, sys, numpy as np
src, dst = sys.argv[1], sys.argv[2]
raw = subprocess.run(['ffmpeg','-v','error','-i',src,'-af','silenceremove=start_periods=1:start_threshold=-55dB','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout
y = np.frombuffer(raw,np.float32).reshape(-1,2).copy()
m = np.abs(y).max(1); act = y[m > 10**(-40/20)]
rms = np.sqrt((act**2).mean()); g = 10**(-16/20)/rms
y *= g; pk = np.abs(y).max()
if pk > 10**(-1/20): y *= 10**(-1/20)/pk
n = len(y); a = int(.004*48000); b = int(.012*48000)
y[:a] *= np.linspace(0,1,a)[:,None]; y[-b:] *= np.linspace(1,0,b)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s16le',dst],input=y.astype(np.float32).tobytes(),check=True)
print(dst, 'gain dB', round(20*np.log10(g),1), 'peak', round(20*np.log10(np.abs(y).max()),1))
