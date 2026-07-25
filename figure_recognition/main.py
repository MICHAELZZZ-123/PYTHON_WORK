import torch
from data import Minist
import numpy as np
import torchvision.transforms as T
from tqdm import tqdm

class AddNoise:
    def __init__(self,scale=0.05):
        self.scale=scale
    def __call__(self,img):
        return img+torch.randn_like(img)*self.scale

augment=T.Compose([
    AddNoise(0.3),
    T.RandomAffine(degrees=10,translate=(0.1,0.1)),
    T.RandomPerspective(distortion_scale=0.2,p=0.3),
    T.RandomInvert(p=0.5),
    T.ElasticTransform(alpha=25.0,sigma=3.0),
])

ds=Minist(64)
# assert ds.has_next()
# X,Y=ds.next()
# print(Y)
W1=(torch.randn(784,256)*(2/784)**0.5).requires_grad_().to(dtype=torch.float32)
b1=torch.zeros(256,requires_grad=True).to(dtype=torch.float32)
W2=(torch.randn(256,64)*(2/256)**0.5).requires_grad_().to(dtype=torch.float32)
b2=torch.zeros(64,requires_grad=True).to(dtype=torch.float32)
W3=(torch.randn(64,10)*(2/64)**0.5).requires_grad_().to(dtype=torch.float32)
b3=torch.zeros(10,requires_grad=True).to(dtype=torch.float32)
paremeters=[W1,b1,W2,b2,W3,b3]
def forward(X):
    h1=torch.relu(X@W1+b1)
    h2=torch.relu(h1@W2+b2)
    logits=h2@W3+b3
    return logits
f_loss=torch.nn.CrossEntropyLoss()
# X,Y=ds.next()
# X=X.to(dtype=torch.float32)
# logits=forward(X)
# print(logits.shape)
EPOCHS=20
LR=0.05
i=0
losses=[]
for epoch in range(EPOCHS):
    pbar=tqdm(desc=f"epoch {epoch+1}/{EPOCHS}")
    while ds.has_next():
        i+=1
        X,Y_actual=ds.next()
        X=augment(X.reshape(-1,1,28,28)).reshape(-1,784)
        X=X.clamp(0,1)
        Y_pred=forward(X)
        loss=f_loss(Y_pred,Y_actual.long())
        loss.backward()
        with torch.no_grad():
            for p in paremeters:
                p-=LR*p.grad
                p.grad.zero_()
        loss_val=loss.item()
        losses.append(loss_val)
        pbar.update(1)
        pbar.set_postfix(loss=f"{loss_val:.4f}")
    pbar.close()
    ds.reset()
print(f"steps: {len(losses)}")

import matplotlib.pyplot as plt
plt.plot(losses)
plt.xlabel("step")
plt.ylabel("loss")
plt.title("training loss")
plt.savefig("figure_recognition/loss.png")
plt.close()
print("saved loss.png")

# load testnumber.jpg as 28x28 grayscale
from PIL import Image
test_img=np.array(Image.open("figure_recognition/testnumber.jpg").convert("L").resize((28,28)),dtype=np.float32)/255.0
test_img=1.0-test_img  # invert: black-on-white → white-on-black
# predict
X_test=torch.from_numpy(test_img.reshape(1,-1))
logits=forward(X_test)
probs=torch.softmax(logits,dim=1).squeeze()
pred=probs.argmax().item()
for digit,p in enumerate(probs.tolist()):
    print(f"{digit}: {p:.4f}")
print(f"predicted: {pred}")