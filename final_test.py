import os, sys, time, io
from PIL import Image, ImageDraw
import numpy as np

img = Image.new('RGB',(700,120),'white'); d=ImageDraw.Draw(img)
d.text((20,40),'Convention de securite: consignation',fill='black')
b = io.BytesIO(); img.save(b,'PNG'); data = b.getvalue()

from hermes_local.knowledge.knowledge_base import _ocr_image_bytes
from hermes_local.core.config import Config
print('config OCR_BACKEND =', Config.OCR_BACKEND, flush=True)
t0=time.time(); r=_ocr_image_bytes(data); dt=time.time()-t0
print('OCR result :', r, flush=True)
print('OCR time   : %.2fs' % dt, flush=True)
