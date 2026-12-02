# depth + character mask for each scene image -> an/<name>_depth.png, an/<name>_mask.png
import sys, numpy as np, onnxruntime as ort
from PIL import Image
from rembg import remove, new_session
names = sys.argv[1:]
D = ort.InferenceSession('/root/models/da_vits.onnx', providers=['CPUExecutionProvider'])
R = new_session('isnet-general-use')
for n in names:
    p = f'a/{n}.webp' if __import__('os').path.exists(f'a/{n}.webp') else f'a/{n}.png'
    im = Image.open(p).convert('RGB')
    x = np.asarray(im.resize((518, 518), Image.BICUBIC)).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = D.run(None, {'image': x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    Image.fromarray((d * 255).astype('uint8')).resize(im.size, Image.BICUBIC).save(f'an/{n}_depth.png')
    m = remove(im, session=R, only_mask=True)
    m.save(f'an/{n}_mask.png'); print(n, im.size)
