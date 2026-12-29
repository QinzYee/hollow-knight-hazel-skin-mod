import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
def cool(im):
    data=np.array(im)
    rgb=data[:,:,:3].astype(np.float32)
    r,g,b=rgb.transpose(2,0,1)
    y=(r+2*g+b)/4
    # Neutralise brown linework and lavender half-tones. Keep the cherries red.
    bright=np.clip((y-210)/24,0,1)
    ink=np.clip((58-y)/28,0,1)
    grey=np.clip((y-105)/50,0,1)*(1-bright)*np.clip((37-np.abs(b-r)-np.abs(r-g))/18,0,1)
    result=rgb+np.array([-10,-2,6])
    def mix(c,w):return result*(1-w[:,:,None])+c*w[:,:,None]
    result=mix(y[:,:,None]+[-20,-10,4],grey)
    result=mix(y[:,:,None]+[1,6,14],bright)
    result=mix(y[:,:,None]+[-10,-9,0],ink)
    mint=np.clip((g-np.maximum(r,b)+2)/13,0,1)*np.clip((y-96)/45,0,1)
    mint=np.maximum(mint,maximum_filter(mint,3)*.29*grey)
    target=np.array([79,216,166])+(y[:,:,None]-202)*.65
    result=mix(rgb*.65+target*.35-[3,5,4],mint)
    data[:,:,:3]=np.clip(result,0,255).astype('uint8')
    return Image.fromarray(data)
