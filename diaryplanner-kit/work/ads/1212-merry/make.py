from PIL import Image, ImageDraw, ImageFont, ImageFilter
I='/tmp/claude-0/-home-user/dcde057d-ca8f-555a-95fd-de2e98fc471b/images/'
P='/home/user/diary-planner/public/'
FT='/home/user/powerpoint-coachtarn/diaryplanner-kit/fonts/'
O='/tmp/claude-0/-home-user/dcde057d-ca8f-555a-95fd-de2e98fc471b/scratchpad/x1212/'
L=lambda f: Image.open(I+f).convert('RGBA')
mask_hero=Image.open(P+'images/themes/pink/hero-mobile.webp').getchannel('A')
mask_bag=Image.open(P+'stickers/holly-jolly-bag.webp').getchannel('A')
def card(path, src_mask=None):
    im=Image.open(P+path)
    if im.mode!='RGBA':
        im=im.convert('RGBA'); m=(src_mask or mask_bag).resize(im.size); im.putalpha(m)
    return im
STY={
 'pink':('stickers/pack-style-pink.webp','Strawberry Milk',22),
 'brown':('stickers/pack-cozy-mocha.webp','Cozy Mocha',20),
 'matcha':('stickers/pack-style-matcha.webp','Matcha Latte',18),
 'classic':('stickers/sticker-set-pack-01.webp','Supply Pack',16),
 'rika':('stickers/pack-rika.webp','RIKA Edition',47),
}
bold=ImageFont.truetype(FT+'LINESeedSansTH_Bd.ttf',25); reg=ImageFont.truetype(FT+'LINESeedSansTH_Rg.ttf',23)
for k,(p2,n2,c2) in STY.items():
    bg=Image.open(I+'103.jpg').convert('RGBA')
    h=Image.open(P+f'images/themes/{k}/hero-mobile.webp').convert('RGBA')
    if Image.open(P+f'images/themes/{k}/hero-mobile.webp').mode!='RGBA': h.putalpha(mask_hero)
    h=h.resize((572,468),Image.LANCZOS); bg.alpha_composite(h,(194,404))
    bg.alpha_composite(L('98.png'),(626,688))
    bg.alpha_composite(L('99.png'),(51,769))
    cards=[(card('stickers/holly-jolly-bag-full.webp'),'Holly Jolly',16),(card(p2),n2,c2),(card('stickers/pack-essentials.webp'),'Essentials',6),(card('stickers/pack-month-by-month.webp'),'Month by Month',24)]
    d=ImageDraw.Draw(bg)
    for i,(im,n,c) in enumerate(cards):
        x=68+i*195; im=im.resize((178,180),Image.LANCZOS)
        sh=Image.new('RGBA',(218,220),(0,0,0,0)); sa=im.getchannel('A').point(lambda v:int(v*0.35)); sh.paste((0,0,0,255),(20,24),sa); sh=sh.filter(ImageFilter.GaussianBlur(8))
        bg.alpha_composite(sh,(x-20,918-18)); bg.alpha_composite(im,(x,918))
        cx=x+89
        for t,f,y in [(n,bold,1124),(f'{c} ชิ้น',reg,1153)]:
            d.text((cx+1,y+2),t,font=f,fill=(0,0,0,110),anchor='mm'); d.text((cx,y),t,font=f,fill='white',anchor='mm')
    for f,xy in [('100.png',(0,536)),('102.png',(730,447)),('101.png',(762,993))]:
        bg.alpha_composite(L(f),xy)
    bg.convert('RGB').save(O+f'1212-{k}.jpg',quality=94)
print('ok')
