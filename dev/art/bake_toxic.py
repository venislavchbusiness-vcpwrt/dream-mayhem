# out/toxic.raw -> ../../img/b0..b9.webp, the same cut, colour step and quality as the first arena (end of bake.py)
import cv2,numpy as np
from sheet import load
A=load('out/toxic.raw').astype(np.float32);A[...,:3]=np.clip((A[...,:3]-128)*1.08+124,0,255);T=A.shape[1]//10
for k in range(10):cv2.imwrite(f'../../img/b{k}.webp',np.clip(A[:,k*T:(k+1)*T],0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# the moving platform, on its own because it moves
L=load('out/lift.raw').astype(np.float32);L[...,:3]=np.clip((L[...,:3]-128)*1.08+124,0,255);cv2.imwrite('../../img/lift.webp',np.clip(L,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
