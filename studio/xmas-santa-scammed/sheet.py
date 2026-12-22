import glob,sys;from PIL import Image
fs=sorted(glob.glob('stills/*.jpg')); c=6; w,h=432,768; r=(len(fs)+c-1)//c; s=Image.new('RGB',(c*w,r*h))
for i,f in enumerate(fs): s.paste(Image.open(f).resize((w,h),Image.LANCZOS),((i%c)*w,i//c*h))
s.save(sys.argv[1],quality=88)
