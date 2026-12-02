"""Create a contact sheet from browser captures."""
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parent
before=sorted((root/'before').glob('*.jpg'))
after=root/'after'
additional=sorted(set(p.name for p in after.glob('*.jpg'))-set(p.name for p in before))
assert len(before)==10 and len(additional)==11
sheet=Image.new('RGB',(1182,2585),'#101b2d')

def paste(path,x,y):
    with Image.open(path) as image:
        assert image.size==(390,844)
        sheet.paste(image.resize((190,411),Image.Resampling.LANCZOS),(x,y))

for index,path in enumerate(before):
    x=4+index%3*392
    y=8+index//3*430
    paste(path,x,y)
    paste(after/path.name,x+196,y)
for index,name in enumerate(additional):
    paste(after/name,4+index%6*196,1730+index//6*430)
sheet.save(root/'comparison.jpg',quality=89)
