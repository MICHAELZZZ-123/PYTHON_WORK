import torch
from data import Minist
import numpy as np
import torchvision.transforms as T
from tqdm import tqdm

# fix random seed for reproducible weight init and shuffles
torch.manual_seed(3407)

# ---- custom transform: Gaussian noise (compatible with torchvision.Compose) ----
class AddNoise:
    def __init__(self,scale=0.05):
        self.scale=scale              # standard deviation of noise
    def __call__(self,img):
        return img+torch.randn_like(img)*self.scale  # add independent Gaussian noise per pixel

# ---- data augmentation pipeline (applied to every training batch) ----
augment=T.Compose([
    AddNoise(0.08),                                    # 1. mild Gaussian noise (custom, applied first)
    T.RandomAffine(degrees=360,translate=(0.1,0.1)),    # 2. ±360° rotation, ±10% translation
    T.RandomPerspective(distortion_scale=0.2,p=0.3),   # 3. 30% chance mild perspective warp
    T.RandomInvert(p=0.5),                             # 4. 50% chance invert colors (MNIST is white-on-black, real ink is black-on-white)
    T.ElasticTransform(alpha=25.0,sigma=3.0),          # 5. elastic deformation (simulates handwriting variation)
])

# ---- dataset ----
ds=Minist(64)

# ---- model parameters: 4-layer MLP (784→512→256→128→10) ----
# weights use Kaiming init: randn * sqrt(2/fan_in) — preserves variance through ReLU
# all biases start at zero
W0=(torch.randn(784,512)*(2/784)**0.5).requires_grad_().to(dtype=torch.float32)    # input → hidden0
b0=torch.zeros(512,requires_grad=True).to(dtype=torch.float32)
W1=(torch.randn(512,256)*(2/512)**0.5).requires_grad_().to(dtype=torch.float32)    # hidden0 → hidden1
b1=torch.zeros(256,requires_grad=True).to(dtype=torch.float32)
W2=(torch.randn(256,128)*(2/256)**0.5).requires_grad_().to(dtype=torch.float32)    # hidden1 → hidden2
b2=torch.zeros(128,requires_grad=True).to(dtype=torch.float32)
W3=(torch.randn(128,10)*(2/128)**0.5).requires_grad_().to(dtype=torch.float32)     # hidden2 → output (logits)
b3=torch.zeros(10,requires_grad=True).to(dtype=torch.float32)
paremeters=[W0,b0,W1,b1,W2,b2,W3,b3]  # flat list for optimizer

# ---- forward pass ----
def forward(X):
    """X: (batch, 784) → logits: (batch, 10). No softmax — CrossEntropyLoss handles that."""
    h0=torch.relu(X@W0+b0)    # (batch, 512)
    h1=torch.relu(h0@W1+b1)   # (batch, 256)
    h2=torch.relu(h1@W2+b2)   # (batch, 128)
    logits=h2@W3+b3           # (batch, 10) — raw scores, no activation on output
    return logits

# ---- loss: combines log_softmax + NLL in one stable op ----
f_loss=torch.nn.CrossEntropyLoss()

# ---- training config ----
EPOCHS=30
LR=0.001
# Adam: adaptive per-parameter learning rates + momentum + RMS scaling
# weight_decay=1e-4: L2 regularization, prevents weight blow-up
optimizer=torch.optim.Adam(paremeters,lr=LR,weight_decay=1e-4)

# ---- training loop ----
i=0                   # global step counter (across all epochs)
losses=[]             # per-batch loss history (for the final loss plot)
for epoch in range(EPOCHS):
    # progress bar: one per epoch, shows batch progress with running avg/std loss
    total_batches=(len(ds.order)+ds.bs-1)//ds.bs  # ceil(60000 / 64) = 938
    pbar=tqdm(total=total_batches,desc=f"epoch {epoch+1}/{EPOCHS}")
    epoch_loss=0.0       # sum of losses this epoch (for running mean)
    epoch_loss_sq=0.0    # sum of squared losses (for running std)
    epoch_steps=0        # number of batches processed this epoch

    while ds.has_next():
        i+=1
        # 1. get batch, reshape to (batch,1,28,28) for torchvision, augment, flatten back
        X,Y_actual=ds.next()
        X=augment(X.reshape(-1,1,28,28)).reshape(-1,784)
        X=X.clamp(0,1)   # ensure pixels stay in [0,1] after noise/augmentation

        # 2. forward → loss → backward → update
        Y_pred=forward(X)
        loss=f_loss(Y_pred,Y_actual.long())
        loss.backward()          # compute gradients for all parameters
        optimizer.step()         # update parameters using Adam
        optimizer.zero_grad()    # clear gradients for next batch (prevents accumulation)

        # 3. track loss for progress bar and final plot
        loss_val=loss.item()
        losses.append(loss_val)
        epoch_loss+=loss_val
        epoch_loss_sq+=loss_val*loss_val
        epoch_steps+=1

        # 4. update running statistics on the progress bar
        avg=epoch_loss/epoch_steps                      # running mean
        std=(epoch_loss_sq/epoch_steps-avg*avg)**0.5    # running std: sqrt(E[X²] - E[X]²)
        pbar.update(1)
        pbar.set_postfix(avg=f"{avg:.4f}",std=f"{std:.4f}")

    pbar.close()
    ds.reset()  # re-shuffle order for next epoch

print(f"steps: {len(losses)}")

# ---- save loss plot ----
import matplotlib.pyplot as plt
plt.plot(losses)
plt.xlabel("step")
plt.ylabel("loss")
plt.title("training loss")
plt.savefig("figure_recognition/loss.png")
plt.close()
print("saved loss.png")

# ---- predict on custom test image ----
from PIL import Image
# load, convert to grayscale, resize to 28x28, normalize to [0,1]
test_img=np.array(Image.open("figure_recognition/testnumber.jpg").convert("L").resize((28,28)),dtype=np.float32)/255.0
test_img=1.0-test_img  # invert colors: black-on-white → white-on-black (MNIST format)
# feed through the trained network
X_test=torch.from_numpy(test_img.reshape(1,-1))  # (1, 784)
logits=forward(X_test)                            # (1, 10)
probs=torch.softmax(logits,dim=1).squeeze()       # convert logits to probabilities
pred=probs.argmax().item()                        # highest-probability digit
# print all class probabilities
for digit,p in enumerate(probs.tolist()):
    print(f"{digit}: {p:.4f}")
print(f"predicted: {pred}")