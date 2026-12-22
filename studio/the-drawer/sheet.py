import glob,sys;from PIL import Image
fs=sorted(glob.glob('stills/*.png')); c=6; w,h=360,640; s=Image.new('RGB',(c*w,(len(fs)+c-1)//c*h))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w,h)),((i%c)*w,i//c*h))
s.save(sys.argv[1],quality=90)
