# MNIST Digit Recognition — Project Notes

## Overview

A from-scratch neural network built with raw PyTorch tensors to classify handwritten digits (0–9) from the MNIST dataset. No `nn.Module`, no `nn.Linear`, no training framework — every weight, bias, forward pass, and optimizer step is written explicitly.

**Architecture:** `784 → 512 → 256 → 128 → 10` (4-layer MLP, ~530k parameters)
**Optimizer:** Adam with weight decay
**Augmentation:** Custom pipeline with noise, affine transforms, perspective, inversion, elastic deformation

---

## File: `data.py` — Dataset Loader

### Class: `Minist`

A batch-iterable MNIST dataset that pre-loads all 60,000 training images into GPU/CPU memory once, then serves shuffled batches via index indirection.

### `__init__(self, batch_size)`

| Step | What happens |
|------|-------------|
| 1 | Reads `mnist/train/labels.csv` via `csv.reader` — each row is `(filename, label)`, e.g. `("00000.png", "5")` |
| 2 | Skips the CSV header row |
| 3 | Allocates two numpy arrays: `X_all` shape `(60000, 784)`, `Y_all` shape `(60000,)` — both `float32` |
| 4 | Iterates over every file, opens it with PIL, converts to grayscale (`"L"` mode), converts to float32 numpy array, flattens `(28,28)` → `(784,)`, and writes into `X_all[i]` |
| 5 | Divides all pixel values by 255 so they live in `[0, 1]` |
| 6 | Wraps both arrays as torch tensors (`torch.from_numpy` — shares memory, zero-copy) |
| 7 | Creates `self.order = [0, 1, 2, ..., 59999]` and shuffles it — this is the iteration order |

**Memory footprint:** ~188 MB for `X_all` + ~240 KB for `Y_all` + ~480 KB for `order`.

**Design decision:** Images are stored in CSV order (sorted by filename). Shuffling is done via `self.order` — a list of integer indices. This means `reset()` only has to shuffle a list of 60k integers (~milliseconds), not rebuild tensors (~seconds). This is the key performance optimization — earlier versions rebuilt the 188 MB tensor every epoch.

### `has_next(self)` → `bool`

Returns `True` while `pos` is a valid index in `self.order`. After the last batch, `pos == len(self.order)` and this returns `False`.

### `next(self)` → `(X, Y)`

| Step | What happens |
|------|-------------|
| 1 | Computes `start = pos`, `end = min(len(order), pos + batch_size)` |
| 2 | Advances `pos = end` |
| 3 | Slices `idx = self.order[start:end]` — the indices for this batch |
| 4 | Returns `self.X_all[idx]` and `self.Y_all[idx]` — **fancy indexing** on tensors |

**Last batch handling:** If batch_size doesn't evenly divide 60,000 (e.g., `bs=37` → `60000/37 = 1621.6`), the last batch has 23 samples. `end = min(60000, pos + bs)` handles this naturally — the slice is shorter, and `idx` has 23 elements. No zero-padding.

**Why fancy indexing (`X_all[idx]`) instead of contiguous slicing (`X_all[start:end]`):** Because `self.order` is shuffled, row `i` of the shuffled order corresponds to some original row `order[i]`. Fancy indexing creates a new tensor view with the correct rows in the correct order. This is a shallow copy — the underlying storage is shared, so no extra memory is allocated per batch.

### `reset(self)`

```python
self.pos = 0
random.shuffle(self.order)
```

Two operations, both O(n) on a 480 KB list of ints. No tensor allocation, no disk I/O, no numpy allocation. This is the reason the loader doesn't slow down over epochs.

### `__name__ == "__main__"` — Verification block

Runs one full epoch with `batch_size=37` (chosen because 60,000 is not divisible by 37, ensuring a partial last batch) and checks:

- **Shapes:** every batch has correct `(bs, 784)` for X and `(bs,)` for Y
- **Pixel range:** all values in `[0.0, 1.0]`
- **No zero-rows:** no all-zero padding rows in any batch
- **Label validity:** every label is a digit 0–9
- **No duplicates:** every index from `order` appears exactly once
- **Partial last batch:** last batch has fewer than 37 samples
- **Total count:** exactly 60,000 samples returned
- **Exhaustion:** `has_next()` returns `False` after iteration

Run with: `python3.14 figure_recognition/data.py`

---

## File: `main.py` — Training Pipeline

### Seed (line 7)

```python
torch.manual_seed(3407)
```

3407 is a common community seed — any fixed seed ensures reproducible weight initialization and shuffles.

### Custom Transform: `AddNoise` (lines 9–13)

A callable class compatible with `torchvision.transforms.Compose`. Adds Gaussian noise with configurable standard deviation to each image tensor.

```python
class AddNoise:
    def __init__(self, scale=0.05):   # std dev of noise
        self.scale = scale
    def __call__(self, img):           # img shape: (C, H, W)
        return img + torch.randn_like(img) * self.scale
```

Placed **first** in the compose so noise is applied to the clean image before geometric transforms. Current scale is 0.08 (mild grain).

### Augmentation Pipeline (lines 15–21)

```python
augment = T.Compose([
    AddNoise(0.08),                                    # 1. Gaussian noise (custom)
    T.RandomAffine(degrees=10, translate=(0.1, 0.1)),  # 2. ±10° rotate, ±10% shift
    T.RandomPerspective(distortion_scale=0.2, p=0.3),  # 3. 30% chance mild perspective warp
    T.RandomInvert(p=0.5),                             # 4. 50% chance invert colors
    T.ElasticTransform(alpha=25.0, sigma=3.0),         # 5. Local elastic deformation
])
```

**Why each transform:**
- **Noise:** Makes the model robust to pixel-level variation (camera sensor noise, JPEG artifacts)
- **Affine (rotate + translate):** Digits aren't always perfectly centered and upright
- **Perspective:** Simulates photos taken at slight angles
- **Invert (50%):** MNIST is white-on-black, but real handwriting is black-on-white. At 50%, the model sees both and learns color-invariant features
- **Elastic:** Simulates natural handwriting variation — strokes that stretch and curve differently

**Application in the training loop (line 60):**
```python
X = augment(X.reshape(-1, 1, 28, 28)).reshape(-1, 784)
```
Batches come as `(batch, 784)` flat vectors. They're reshaped to `(batch, 1, 28, 28)` (adds channel dim), passed through the compose, then flattened back. The `clamp(0, 1)` on line 61 ensures no pixel leaves the valid range after noise/augmentation.

### Weight Initialization (lines 27–34)

All weights use **Kaiming (He) initialization**: `randn * sqrt(2 / fan_in)`. This preserves variance through ReLU layers, preventing exploding or vanishing activations.

| Layer | Shape | Fan-in | Scale | Purpose |
|-------|-------|--------|-------|---------|
| W0 | 784×512 | 784 | `sqrt(2/784)` | Input → first hidden |
| W1 | 512×256 | 512 | `sqrt(2/512)` | Compression |
| W2 | 256×128 | 256 | `sqrt(2/256)` | Compression |
| W3 | 128×10 | 128 | `sqrt(2/128)` | → logits |

All biases are initialized to zero. All tensors have `requires_grad=True` and are cast to `float32`.

### Forward Pass (lines 36–41)

```python
def forward(X):            # X: (batch, 784)
    h0 = relu(X @ W0 + b0)  # → (batch, 512)
    h1 = relu(h0 @ W1 + b1) # → (batch, 256)
    h2 = relu(h1 @ W2 + b2) # → (batch, 128)
    logits = h2 @ W3 + b3   # → (batch, 10)  — no activation on output
    return logits
```

**Why no softmax in forward:** `CrossEntropyLoss` expects raw logits — it applies `log_softmax` internally for numerical stability. Applying softmax before the loss would double-softmax and break gradients.

**Why no activation on the output layer:** The output needs to produce unbounded real numbers (logits). ReLU would clamp negative values to zero, making some classes unreachable.

### Loss Function (line 42)

```python
f_loss = torch.nn.CrossEntropyLoss()
```

Combines `log_softmax` + `negative log-likelihood` in one numerically stable operation. Input: logits `(batch, 10)`, target: integer labels `(batch,)`.

### Optimizer (line 49)

```python
optimizer = torch.optim.Adam(paremeters, lr=0.001, weight_decay=1e-4)
```

**Adam** maintains per-parameter learning rates using first-moment (mean) and second-moment (variance) estimates of gradients. Benefits over plain SGD:

- **Adaptive learning rates:** Parameters with small gradients get larger updates, parameters with large gradients get smaller updates
- **Momentum (first moment):** Smooths gradient direction, dampens oscillations
- **RMS scaling (second moment):** Normalizes by gradient magnitude, works well with sparse gradients

**Weight decay (1e-4):** Adds L2 regularization `loss += λ * ||w||²`. Prevents weights from growing large, which encourages simpler decision boundaries and reduces overfitting. Applied in Adam's update step (decoupled weight decay, not standard L2).

### Training Loop (lines 52–77)

```
for each epoch (30 total):
    create tqdm progress bar
    reset dataset position + shuffle
    while batches remain:
        1. get next batch (X, Y)
        2. reshape → augment → flatten → clamp
        3. forward pass → logits
        4. compute cross-entropy loss
        5. backward pass (compute gradients)
        6. optimizer.step() (update weights)
        7. optimizer.zero_grad() (clear gradients for next batch)
        8. track loss, update running avg and std on progress bar
    save loss plot
```

**Running statistics per epoch (lines 54–56, 72–75):**
- `epoch_loss`: sum of losses, for running mean
- `epoch_loss_sq`: sum of squared losses, for running std
- `avg = epoch_loss / epoch_steps`
- `std = sqrt(epoch_loss_sq / epoch_steps - avg²)` — the identity `Var(X) = E[X²] - E[X]²`

These update incrementally without storing all batch losses, and display on the tqdm bar as `avg=0.1234 std=0.0567`.

### Loss Plot (lines 80–87)

After training, the full per-batch loss history is plotted and saved to `figure_recognition/loss.png`. The x-axis is the step number (batch), y-axis is loss. Expect to see a noisy downward trend — noise comes from augmentation and small batch size.

### Test Image Prediction (lines 89–100)

```python
test_img = load("testnumber.jpg")  # PIL → grayscale → resize 28×28 → float32 / 255
test_img = 1.0 - test_img          # invert colors: black-on-white → white-on-black
X_test = tensor(test_img.reshape(1, -1))
logits = forward(X_test)
probs = softmax(logits)
pred = argmax(probs)
```

**Why the color inversion (line 92):** MNIST training data is white digits (pixel ≈ 1.0) on black background (pixel ≈ 0.0). A photo of handwritten text is the opposite — dark ink on light paper. `1.0 - img` flips this so the model sees the same format it trained on.

After prediction, all 10 class probabilities are printed alongside the final prediction.

---

## Key Design Decisions

### 1. Pre-loading vs lazy loading
**Choice:** Pre-load all 60k images into ~188 MB of RAM.
**Trade-off:** Uses more memory upfront but makes each epoch nearly instant (just tensor slicing). Without pre-loading, each epoch would re-read 60k PNG files from disk, which is bottlenecked by filesystem and PIL decode.

### 2. Index indirection (`self.order`)
**Choice:** Store images in CSV order, shuffle via an index array.
**Why:** `reset()` only shuffles a 480 KB list of ints. The alternative — rebuilding the tensor in shuffled order — allocates 188 MB and stresses the garbage collector.

### 3. Manual parameters instead of `nn.Module`
**Choice:** Raw tensors with `requires_grad_()` instead of `nn.Linear`.
**Why:** Full visibility into every operation. You see the matrix multiply, the bias add, the activation. Good for learning — nothing is hidden behind an abstraction.

### 4. Adam instead of SGD
**Choice:** Adam with `lr=0.001`, `weight_decay=1e-4`.
**Why:** The network is 5 layers deep with ReLU. Plain SGD without momentum struggles to propagate gradients through that depth. Adam's adaptive per-parameter learning rates handle varying gradient scales across layers automatically.

### 5. `RandomInvert(p=0.5)` instead of `p=0.1`
**Choice:** 50% of training batches have inverted colors.
**Why:** The model should be equally good at recognizing white-on-black AND black-on-white digits. At 50%, neither format dominates, and the model learns color-invariant features. The test image still needs manual inversion (line 92) because inference has no augmentation, but the model handles both.

### 6. Funnel architecture (784→512→256→128→10)
**Choice:** Each layer compresses by roughly half.
**Why:** Forces the network to learn progressively more abstract, compressed representations. The bottleneck (128→10) ensures the final features are highly discriminative. A wide-then-narrow design (like the earlier 784→784→256) wastes parameters on the first layer without forcing compression.

---

## Usage

### Verify data loader
```bash
python3.14 figure_recognition/data.py
```

### Train the model
```bash
python3.14 figure_recognition/main.py
```

### Test on a custom image
Place your handwritten digit as `figure_recognition/testnumber.jpg`, then run `main.py`. The model will print all class probabilities and the prediction.

### Expected output
- tqdm progress bars for image loading + each epoch with running avg/std loss
- `loss.png` saved after training completes
- Prediction probabilities for `testnumber.jpg`

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.13.0+ | Tensors, autograd, Adam, CrossEntropyLoss |
| `torchvision` | 0.28.0+ | Image transforms (Affine, Perspective, Invert, Elastic) |
| `numpy` | — | Array allocation during pre-loading |
| `PIL` (Pillow) | — | PNG decoding |
| `matplotlib` | 3.11+ | Loss plot generation |
| `tqdm` | 4.69+ | Progress bars |

---

## Known Limitations

1. **Paths are relative** to the repo root (`figure_recognition/mnist/...`). Running from another directory will fail.
2. **No validation split** — no way to detect overfitting during training.
3. **No GPU support** — everything runs on CPU (no `.cuda()` or `.to(device)` calls).
4. **Test image requires manual color inversion** — assumes black-on-white input.
5. **Single test image** — no test-set accuracy metric to track real generalization.
