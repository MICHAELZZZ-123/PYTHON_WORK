# MNIST Digit Recognition — Project Notes

## Overview

This folder contains two implementations of a neural network that classifies one
handwritten digit (0–9) from the MNIST dataset:

1. **Current implementation:** `ntdataset.py` + `ptmodel.py` + `train.py`. This
   uses the standard PyTorch `Dataset`, `DataLoader`, and `nn.Module` APIs,
   trains for 10 epochs, and evaluates both clean and augmented test data after
   every epoch. This is the implementation to extend.
2. **Legacy educational implementation:** `data.py` + `main.py`. This builds the
   same network from raw tensors so that every weight, bias, matrix multiply,
   forward pass, and optimizer step is visible. It trains for 30 epochs, writes
   `loss.png`, and predicts `testnumber.jpg`.

The two implementations are independent. `train.py` does not import or call
`data.py` or `main.py`, and the legacy path does not use `NTDataset` or
`NumberTeller`.

**Architecture:** `784 → 512 → 256 → 128 → 10` (four Linear transformations,
three hidden layers, exactly 567,434 trainable parameters)

**Optimizer:** `torch.optim.Adam`, learning rate `0.001`, weight decay `1e-4`

**Current augmentation schedule:** epochs 1–2 are clean; epoch 3 starts at
7.14% strength; strength then increases linearly and reaches 100% in epoch 10.

**Legacy augmentation schedule:** epochs 1–3 are clean; epochs 4–13 rise from
10% to 100% strength; epochs 14–30 stay at 100%.

The model accepts a flattened 28×28 grayscale image and returns ten raw class
scores (logits).

---

## File: `data.py` — Legacy Dataset Loader

### Class: `Minist`

A custom MNIST loader used only by legacy `main.py`. It pre-loads all 60,000
training images into CPU memory, then manually serves shuffled batches through
`has_next()` and `next()`. It does not implement Python's iterator protocol and
never moves data to a GPU.

### `__init__(self, batch_size)`

| Step | What happens |
|------|-------------|
| 1 | Reads `figure_recognition/mnist/train/labels.csv` via `csv.reader` — each row is `(filename, label)`, e.g. `("00000.png", "5")` |
| 2 | Skips the CSV header row |
| 3 | Allocates two numpy arrays: `X_all` shape `(60000, 784)`, `Y_all` shape `(60000,)` — both `float32` |
| 4 | Iterates over every file, opens it with PIL, converts to grayscale (`"L"` mode), converts to float32 numpy array, flattens `(28,28)` → `(784,)`, and writes into `X_all[i]` |
| 5 | Divides all pixel values by 255 so they live in `[0, 1]` |
| 6 | Wraps both arrays as torch tensors (`torch.from_numpy` — shares memory, zero-copy) |
| 7 | Creates `self.order = [0, 1, 2, ..., 59999]` and shuffles it — this is the iteration order |

**Raw tensor memory:** 188,160,000 bytes (179.44 MiB) for `X_all` and
240,000 bytes (0.23 MiB) for `Y_all`. The list itself holds about 480 KB of
references on a 64-bit Python build, but its integer objects and list overhead
make the real Python-object footprint larger than 480 KB.

**Design decision:** Images are stored in CSV order. The supplied CSV happens to
be ordered by filename, but the code itself does not sort it. Shuffling is done
through `self.order`, a list of integer indices. Therefore `reset()` shuffles
indices instead of rebuilding the large image tensor or reopening PNG files.

### `has_next(self)` → `bool`

Returns `True` while `pos` is a valid index in `self.order`. After the last batch, `pos == len(self.order)` and this returns `False`.

### `next(self)` → `(X, Y)`

| Step | What happens |
|------|-------------|
| 1 | Computes `start = pos`, `end = min(len(order), pos + batch_size)` |
| 2 | Advances `pos = end` |
| 3 | Slices `idx = self.order[start:end]` — the indices for this batch |
| 4 | Returns `self.X_all[idx]` and `self.Y_all[idx]` — **fancy indexing** on tensors |

**Last batch handling:** If batch size does not evenly divide 60,000 (for
example, `bs=37` gives `60000/37 ≈ 1621.62`), the last batch has 23 samples.
`end = min(60000, pos + bs)` handles this naturally: the slice is shorter, and
`idx` has 23 elements. No zero-padding is added.

**Why fancy indexing (`X_all[idx]`) instead of contiguous slicing
(`X_all[start:end]`):** Because `self.order` is shuffled, each batch needs rows
from unrelated positions in the source tensor. Advanced/fancy indexing creates
a **new tensor containing those rows** in shuffled order. It is not a view and
does allocate batch-sized storage. By contrast, the earlier
`torch.from_numpy(X_all)` conversion shares the NumPy array's storage.

### `reset(self)`

```python
self.pos = 0
random.shuffle(self.order)
```

Resetting is O(n) in the 60,000 indices and performs no image-tensor allocation,
disk I/O, or NumPy allocation. A later `next()` call does allocate the selected
batch because advanced indexing copies the chosen rows.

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

The verification block does not validate `batch_size` itself. A zero or negative
batch size can prevent forward progress, so production code should reject it.

---

## File: `main.py` — Legacy Training Pipeline

This file deliberately implements the model with raw tensors for educational
visibility. Almost all work occurs at module scope, so importing `main.py` also
loads the dataset and starts training. It has no `if __name__ == "__main__"`
guard and should be treated as an executable legacy script, not a reusable
module.

### Seed (lines 7–8)

```python
torch.manual_seed(3407)
```

3407 is a commonly used community seed. This call reproduces PyTorch weight
initialization and PyTorch-backed transform randomness, but it does **not** seed
Python's separate `random` module. Because `data.py` shuffles with
`random.shuffle`, complete training runs are not reproducible from this line
alone. Full seeding would also call `random.seed(...)`.

### Custom Transform: `AddNoise` (lines 11–15)

A callable class compatible with `torchvision.transforms.Compose`. Adds Gaussian noise with configurable standard deviation to each image tensor.

```python
class AddNoise:
    def __init__(self, scale=0.05):   # std dev of noise
        self.scale = scale
    def __call__(self, img):           # actual training shape: (N, C, H, W)
        return img + torch.randn_like(img) * self.scale
```

Placed **first** in the compose so noise is applied to the clean image before geometric transforms. Its scale rises from 0.003 at 10% strength to a maximum of 0.03.

### Progressive Augmentation Pipeline

```python
return T.Compose([
    AddNoise(0.03 * strength),
    T.RandomAffine(
        degrees=12.0 * strength,
        translate=(0.08 * strength, 0.08 * strength),
    ),
    T.RandomPerspective(
        distortion_scale=0.1 * strength,
        p=0.15 * strength,
    ),
    T.RandomInvert(p=0.1 * strength),
    T.ElasticTransform(alpha=8.0 * strength, sigma=4.0),
])
```

**Why each transform:**
- **Noise:** Makes the model robust to pixel-level variation (camera sensor noise, JPEG artifacts)
- **Affine (rotate + translate):** Digits aren't always perfectly centered and upright
- **Perspective:** Simulates photos taken at slight angles
- **Invert (up to 10%):** Occasionally exposes the model to the opposite color convention without dominating its MNIST-format training data
- **Elastic:** Simulates natural handwriting variation — strokes that stretch and curve differently

**Application in the training loop:**
```python
if epoch < NO_AUGMENT_EPOCHS:
    augmentation_strength = 0.0
    augment = None
else:
    ramp_epoch = epoch - NO_AUGMENT_EPOCHS + 1
    augmentation_strength = min(1.0, ramp_epoch / AUGMENT_RAMP_EPOCHS)
    augment = build_augment(augmentation_strength)

if augment is not None:
    X = augment(X.reshape(-1, 1, 28, 28)).reshape(-1, 784)
    X = X.clamp(0, 1)
```
`NO_AUGMENT_EPOCHS = 3`, so epochs 1–3 train on clean batches. With `AUGMENT_RAMP_EPOCHS = 10`, strength is 10% at epoch 4, increases by 10 percentage points each epoch, and reaches 100% at epoch 13. The strength scales noise, rotation, translation, perspective distortion/probability, inversion probability, and elastic deformation. `clamp(0, 1)` ensures no augmented pixel leaves the valid range.

Legacy `main.py` calls the torchvision pipeline once on a complete 4-D batch.
`AddNoise` generates independent values for every pixel, but torchvision's
random affine, perspective, inversion, and elastic transforms sample their
random parameters once per transform call, so each such transform is shared by
the images in that batch. `NTDataset` avoids this behavior by applying the
pipeline inside per-sample `__getitem__` calls.

### Weight Initialization (lines 49–56)

All weights use **Kaiming (He) initialization**:
`randn * sqrt(2 / fan_in)`. This scaling is designed to preserve activation
variance through ReLU layers and helps reduce exploding or vanishing signals at
initialization.

| Layer | Shape | Fan-in | Scale | Purpose |
|-------|-------|--------|-------|---------|
| W0 | 784×512 | 784 | `sqrt(2/784)` | Input → first hidden |
| W1 | 512×256 | 512 | `sqrt(2/512)` | Compression |
| W2 | 256×128 | 256 | `sqrt(2/256)` | Compression |
| W3 | 128×10 | 128 | `sqrt(2/128)` | → logits |

All biases are initialized to zero. All tensors have `requires_grad=True` and are cast to `float32`.

### Forward Pass (lines 60–66)

```python
def forward(X):            # X: (batch, 784)
    h0 = relu(X @ W0 + b0)  # → (batch, 512)
    h1 = relu(h0 @ W1 + b1) # → (batch, 256)
    h2 = relu(h1 @ W2 + b2) # → (batch, 128)
    logits = h2 @ W3 + b3   # → (batch, 10)  — no activation on output
    return logits
```

**Why no softmax in forward:** `CrossEntropyLoss` expects raw logits and applies
`log_softmax` internally for numerical stability. Applying softmax first would
feed probabilities where logits are expected, change the objective, and usually
produce poorer gradients.

**Why no activation on the output layer:** The output should be unrestricted raw
scores. ReLU would discard negative evidence and unnecessarily constrain the
class-score space.

### Loss Function (line 69)

```python
f_loss = torch.nn.CrossEntropyLoss()
```

Combines `log_softmax` + `negative log-likelihood` in one numerically stable operation. Input: logits `(batch, 10)`, target: integer labels `(batch,)`.

### Optimizer (line 78)

```python
optimizer = torch.optim.Adam(paremeters, lr=0.001, weight_decay=1e-4)
```

**Adam** maintains per-parameter learning rates using first-moment (mean) and second-moment (variance) estimates of gradients. Benefits over plain SGD:

- **First-moment estimate:** Smooths recent gradient direction, which can reduce
  oscillation.
- **Second-moment estimate:** Scales updates using recent squared-gradient
  magnitudes.
- **Per-parameter adaptation:** Different parameters receive different effective
  step sizes based on their gradient histories.

**Weight decay (`1e-4`):** With the default behavior of `torch.optim.Adam`, this
is coupled L2-style regularization: the penalty is incorporated into the
gradient update. It is **not** decoupled weight decay. Decoupled decay would use
`AdamW` or an explicit supported decoupled option.

### Training Loop (lines 81–129)

```
for each epoch (30 total):
    create tqdm progress bar
    while batches remain:
        1. get next batch (X, Y)
        2. epochs 1–3: keep X clean; epochs 4–13: progressively strengthen augmentation; afterward: use full augmentation
        3. forward pass → logits
        4. compute cross-entropy loss
        5. backward pass (compute gradients)
        6. optimizer.step() (update weights)
        7. optimizer.zero_grad() (clear gradients for next batch)
        8. track loss, update running avg and std on progress bar
    reset dataset position + shuffle for the next epoch
after all epochs:
    save loss plot
    predict testnumber.jpg
```

**Running statistics per epoch (lines 96–126):**
- `epoch_loss`: sum of losses, for running mean
- `epoch_loss_sq`: sum of squared losses, for running std
- `avg = epoch_loss / epoch_steps`
- `std = sqrt(epoch_loss_sq / epoch_steps - avg²)` — the identity `Var(X) = E[X²] - E[X]²`

These update incrementally without storing all batch losses, and display on the tqdm bar as `avg=0.1234 std=0.0567`.

### Loss Plot (lines 133–140)

After training, the full per-batch loss history is plotted and saved to `figure_recognition/loss.png`. The x-axis is the step number (batch), y-axis is loss. Expect to see a noisy downward trend — noise comes from augmentation and small batch size.

### Test Image Prediction (lines 143–156)

```python
test_img = np.array(
    Image.open("figure_recognition/testnumber.jpg")
    .convert("L")
    .resize((28, 28)),
    dtype=np.float32,
) / 255.0
test_img = 1.0 - test_img
X_test = torch.from_numpy(test_img.reshape(1, -1))
logits = forward(X_test)
probs = torch.softmax(logits, dim=1).squeeze()
pred = probs.argmax().item()
```

**Why the color inversion (line 147):** MNIST training data is white digits (pixel ≈ 1.0) on black background (pixel ≈ 0.0). A photo of handwritten text is the opposite — dark ink on light paper. `1.0 - img` flips this so the model sees the same format it trained on.

After prediction, all 10 class probabilities are printed alongside the final prediction.

---

## File: `ntdataset.py` — Current Dataset and Augmentation

`NTDataset` is the current data implementation used by `train.py`. It subclasses
`torch.utils.data.Dataset`, supports both the `train` and `test` splits, resolves
the dataset directory relative to its own source file, validates inputs early,
and works with PyTorch's standard `DataLoader`.

### Class: `AddGaussianNoise` (lines 12–21)

```python
return image + torch.randn_like(image) * self.sigma
```

This creates independent zero-mean Gaussian noise for every pixel. The generated
noise matches the image tensor's shape, dtype, and device. Noise can move values
outside `[0, 1]`; `NTDataset.__getitem__` clamps them after the full transform
pipeline.

### `NTDataset.__init__(self, split="train")` (lines 60–132)

Initialization performs the following work:

| Step | What happens |
|------|--------------|
| 1 | Accepts only `"train"` or `"test"`; invalid split names raise `ValueError` |
| 2 | Resolves `mnist/` relative to `ntdataset.py`, independent of the shell's current directory |
| 3 | Starts with `augmentation_strength = 0.0` |
| 4 | Checks that the selected image directory and `labels.csv` exist |
| 5 | Requires the exact CSV columns `filename,label` |
| 6 | Converts labels to integers once and checks that each is from 0 through 9 |
| 7 | Preserves CSV order as `(image_path, label)` pairs in `self.samples` |
| 8 | Rejects an empty CSV |
| 9 | Loads every referenced image into one compact `torch.uint8` tensor |

Unlike legacy `data.py`, this loader validates dataset structure and label values
before training begins and supports the official 10,000-image test split.

### `_load_images(self)` (lines 134–160)

The cache has shape `(number_of_samples, 1, 28, 28)` and dtype `uint8`:

| Split | Shape | Raw cache bytes | Raw cache size |
|-------|-------|-----------------|----------------|
| Train | `(60000, 1, 28, 28)` | 47,040,000 | 44.86 MiB |
| Test | `(10000, 1, 28, 28)` | 7,840,000 | 7.48 MiB |

Each referenced PNG is opened once, converted to 8-bit grayscale, converted to a
tensor, checked for shape `(1, 28, 28)`, and copied into the preallocated cache.
Caching byte pixels uses one quarter of the raw image memory required by the
legacy float32 cache. The full process uses more memory than these figures
because Python, PyTorch, the model, paths, labels, workers, and native libraries
also occupy memory.

### `augmentation_strength` property (lines 162–184)

The setter accepts a real number in `[0.0, 1.0]`, explicitly rejects booleans,
and rebuilds the augmentation pipeline immediately. At exactly zero it stores
`None`, avoiding all transform work for clean samples.

### `_build_augmentation(self, strength)` (lines 186–200)

At strength 1.0 the current pipeline uses:

| Transform | Maximum setting |
|-----------|-----------------|
| Gaussian noise | sigma `0.03` |
| Random affine | rotation `±12°`, translation up to 8% per axis |
| Random perspective | distortion `0.1`, probability 15% |
| Random inversion | probability 10% |
| Elastic transform | alpha `8.0`, sigma `4.0` |

Every magnitude and probability except elastic `sigma` is multiplied by the
current strength. Transforms are executed per sample in `__getitem__`, so random
choices are independent across samples rather than shared by an entire batch.

### `__len__` and `__getitem__` (lines 202–234)

For one index, `__getitem__`:

1. Retrieves the integer label and cached `uint8` image.
2. Converts the image to a new float32 tensor and divides by 255.
3. Optionally applies augmentation and clamps values to `[0.0, 1.0]`.
4. Flattens `(1, 28, 28)` into `(784,)`.
5. Returns `(image, label)`.

Converting from `uint8` to float32 allocates an independent tensor, so in-place
division and clamping do not modify the cached original. DataLoader stacks image
vectors into `(batch, 784)` and converts Python integer labels into an int64
tensor suitable for `CrossEntropyLoss`.

---

## File: `ptmodel.py` — Current Model

### Class: `NumberTeller`

`NumberTeller` subclasses `torch.nn.Module` and registers four `nn.Linear`
layers plus one shared `nn.ReLU` module:

| Layer | Output shape | Weight and bias parameters |
|-------|--------------|----------------------------|
| `W1 = Linear(784, 512)` | `(batch, 512)` | `784 × 512 + 512 = 401,920` |
| `W2 = Linear(512, 256)` | `(batch, 256)` | `512 × 256 + 256 = 131,328` |
| `W3 = Linear(256, 128)` | `(batch, 128)` | `256 × 128 + 128 = 32,896` |
| `W4 = Linear(128, 10)` | `(batch, 10)` | `128 × 10 + 10 = 1,290` |
| **Total** | | **567,434 trainable parameters** |

The forward pass is:

```python
X = relu(W1(X))
X = relu(W2(X))
X = relu(W3(X))
logits = W4(X)
```

Calling `nt.parameters()` returns all registered weights and biases for the
optimizer. Calling `nt.train()` and `nt.eval()` changes module mode. This model
currently contains no dropout or batch normalization, so those modes do not
change its forward calculation, but using them is correct and supports future
layers.

The current model relies on `nn.Linear`'s default initialization. It does **not**
use the explicit He-normal initialization from legacy `main.py`.

---

## File: `train.py` — Current Training and Evaluation Pipeline

This is the recommended executable entry point. Runtime objects live inside
`main()`, and the module has a main guard, so DataLoader worker processes can
import it without recursively constructing datasets or starting new training
runs.

### Configuration (lines 7–12)

| Setting | Value | Effect |
|---------|-------|--------|
| `BATCH_SIZE` | 32 | 1,875 training batches per epoch; 60,000 divides exactly |
| `TEST_BATCH_SIZE` | 256 | 40 test batches: 39 full batches and one batch of 16 |
| `EPOCHS` | 10 | 18,750 optimizer updates in a complete run |
| `LR` | `0.001` | Adam base learning rate |
| `WEIGHT_DECAY` | `1e-4` | Coupled L2-style decay in default Adam |
| `AUGMENTATION_WORKERS` | 4 | Four worker processes when augmentation is nonzero |

The code does not set a random seed and does not select a device, so it is
nondeterministic and runs on CPU even when CUDA is available.

### `f_aug(current_epoch, max_epochs)` (lines 15–22)

`f_aug` implements the current augmentation curriculum. Progress at or below
15% returns zero, progress at or above 85% returns one, and the interval between
is mapped linearly to `[0, 1]`.

Because the training loop passes zero-based epoch values `0` through `9`, the
actual 10-epoch schedule is:

| Displayed epoch | Strength |
|-----------------|----------|
| 1 | 0% |
| 2 | 0% |
| 3 | 7.14% |
| 4 | 21.43% |
| 5 | 35.71% |
| 6 | 50.00% |
| 7 | 64.29% |
| 8 | 78.57% |
| 9 | 92.86% |
| 10 | 100% |

### DataLoader builders (lines 25–51)

`build_dataloader` shuffles training samples. `build_test_dataloader` preserves
test order. Both use zero workers for clean data and four workers plus
`prefetch_factor=2` when augmentation is active.

This policy avoids worker overhead for simple clean reads and prepares augmented
samples concurrently. The best worker count is system-dependent. On native
Windows, spawned workers can increase memory and startup cost; on Linux/WSL,
copy-on-write sharing can initially reduce duplication. New worker pools are
created for each loader because `persistent_workers=True` is not used.

### `evaluate(...)` (lines 54–89)

Evaluation calls `model.eval()` and uses `torch.inference_mode()` to avoid
building gradient graphs. It calculates:

- sample-weighted average cross-entropy loss;
- total accuracy from `argmax(logits)` predictions; and
- running progress-bar values for both metrics.

Multiplying each mean batch loss by its batch size before accumulation correctly
handles the smaller final test batch.

### `main()` and the epoch loop (lines 92–165)

For every epoch, the current pipeline:

1. Switches the model to training mode.
2. Sets the training dataset's progressive augmentation strength.
3. Builds a shuffled DataLoader.
4. Runs `forward → cross-entropy → backward → Adam step → zero gradients` for
   every batch.
5. Displays the running mean and population standard deviation of batch-average
   training losses.
6. Sets test augmentation to 0% and evaluates all 10,000 clean test samples.
7. Sets test augmentation to 100% and evaluates all 10,000 test samples with
   newly sampled random transforms.

Clean test accuracy measures ordinary MNIST generalization. The augmented score
is a robustness stress test, not a second fixed benchmark: its random inputs are
different each time, so epoch-to-epoch changes contain both model improvement
and augmentation sampling noise.

The current pipeline does **not** save model weights, optimizer state, metrics,
configuration, a plot, or predictions. When the process exits, the trained model
is lost. `loss.png` and the three custom JPEGs belong to the legacy path and are
not read or updated by `train.py`.

---

## Dataset and Generated Assets

### `mnist/`

`manifest.json` declares 28×28 8-bit grayscale PNG images and CSV files with
`filename,label` columns. The supplied data contains 60,000 labeled training
images and 10,000 labeled test images. The image convention is predominantly a
light digit on a dark background.

The dataset also contains `.DS_Store` files and many `._*` AppleDouble sidecar
files copied from macOS. They are metadata, not additional images, and the
loaders ignore them because they read only filenames referenced by the CSVs.

### `loss.png`

This is the per-batch training-loss plot written by legacy `main.py`. A complete
legacy run contains 30 × `ceil(60000 / 64)` = 28,140 updates. The sharp spike at
zero-based plot index 2,814 (optimizer update 2,815) coincides with augmentation
beginning after the first three clean epochs. The plot contains no validation or
test metric and therefore cannot by itself establish generalization.

### Custom JPEGs

- `testnumber.jpg`: handwritten 3; the only custom image read by `main.py`.
- `testnumber2.jpg`: handwritten 7; currently unused.
- `testnumber3.jpg`: processed light-on-dark 7; currently unused. Applying the
  legacy script's unconditional inversion to this already inverted image would
  reverse it away from the normal MNIST convention.

Legacy preprocessing converts the selected JPEG to grayscale, resizes it
directly to 28×28, normalizes, and inverts it. It does not crop the digit,
preserve aspect ratio, pad margins, center by mass, or automatically detect
foreground polarity, so real-photo accuracy may be much worse than MNIST test
accuracy.

### `__pycache__/`

The `.pyc` files are generated, version-specific Python bytecode caches. They
are not source code and can be regenerated by Python.

---

## Key Design Decisions

### 1. Pre-loading vs lazy loading
**Choice:** Both loaders decode each selected PNG once during dataset
construction rather than once per epoch. The legacy loader immediately stores
float32 pixels; `NTDataset` stores compact uint8 pixels and converts individual
samples on access.

**Trade-off:** Startup and memory cost increase, but later epochs avoid tens of
thousands of small-file opens and PNG decodes. Training still performs model
computation, augmentation, copying/collation, and optimizer updates, so epochs
are not literally instantaneous.

### 2. Index indirection (`self.order`)
**Choice:** Store images in CSV order, shuffle via an index array.
**Why:** In legacy `data.py`, `reset()` rearranges indices instead of rebuilding
the full image cache. Each advanced-indexed batch is still copied. In the current
implementation, PyTorch DataLoader owns the sampling and shuffling logic instead
of `self.order`.

### 3. Manual parameters instead of `nn.Module`
**Legacy choice:** Raw tensors with `requires_grad_()` instead of `nn.Linear`.

**Why:** This makes matrix multiplication, bias addition, activation, gradient
tracking, and the optimizer's parameter list visible for learning. The current
implementation correctly uses `nn.Module`, which is easier to save, move between
devices, inspect, test, and extend.

### 4. Adam instead of SGD
**Choice:** Adam with `lr=0.001`, `weight_decay=1e-4`.

**Why:** Adam is a convenient baseline that adapts effective step sizes from
gradient history and often converges with less learning-rate tuning than plain
SGD. This does not mean SGD cannot train this four-Linear-layer network; SGD with
momentum and a tuned schedule is a valid alternative that should be compared
empirically.

### 5. Progressive augmentation, including inversion
**Choice:** Scale transform severity over time. At full strength, random
inversion has probability 0.1, not 0.5.

**Why:** Early clean examples establish the basic digit shapes. Later geometric,
elastic, noise, and occasional polarity changes encourage robustness without
making the hardest synthetic distribution dominate from the first update.
Inversion is sampled per image in `NTDataset`. In legacy `main.py`, the pipeline
is called once per batch, so its inversion decision and geometric transform
parameters are shared by that batch (while Gaussian noise values remain
pixel-wise independent).

### 6. Funnel architecture (784→512→256→128→10)
**Choice:** Each layer compresses by roughly half.

**Why:** The architecture gradually reduces feature width and is simple to
understand. It can learn nonlinear combinations of pixels, but flattening removes
explicit two-dimensional locality. A small convolutional network would normally
use spatial structure and translation locality more efficiently; the MLP remains
appropriate when the goal is to study fully connected networks.

### 7. Clean and augmented evaluation

**Choice:** The current pipeline evaluates the test split once with no
augmentation and once at 100% augmentation after every epoch.

**Why:** Clean accuracy measures normal MNIST performance, while augmented
accuracy measures robustness to the configured distortions. Because the
augmented pass is random, it should be fixed or repeated when strict comparisons
between runs are required. Because the official test set is inspected every
epoch, hyperparameter decisions based on it would leak test information; a
separate validation split is preferable.

---

## Usage

Run these commands from `/home/michaelzzz/python_work` (the directory containing
`figure_recognition/`).

### Verify data loader
```bash
python3.14 figure_recognition/data.py
```

### Train the model
```bash
# Current implementation (recommended)
python3.14 figure_recognition/train.py

# Legacy educational implementation
python3.14 figure_recognition/main.py
```

`train.py` prints train progress plus clean and augmented test metrics but saves
nothing. `main.py` performs a separate 30-epoch training run, saves `loss.png`,
and predicts only `testnumber.jpg`.

### Test on a custom image
There is no standalone prediction entry point and no saved current-model
checkpoint. In the legacy path, place a dark-on-light handwritten digit at
`figure_recognition/testnumber.jpg`, then run `main.py`. It retrains the complete
legacy model before printing all ten probabilities and the predicted digit.

### Expected output

Current `train.py`:

- tqdm progress while 60,000 train and 10,000 test PNGs are loaded;
- one training progress bar per epoch with average and standard-deviation loss;
- clean test loss and accuracy after every epoch; and
- random full-strength augmented test loss and accuracy after every epoch.

Legacy `main.py`:

- loading and epoch progress bars;
- `loss.png` after training; and
- probabilities plus a prediction for `testnumber.jpg`.

---

## Dependencies

The project has no `requirements.txt` or `pyproject.toml`. The versions below are
the versions verified in the working environment, not ranges declared by the
project:

| Package | Version | Purpose |
|---------|---------|---------|
| `Python` | 3.14.4 | Runtime |
| `torch` | 2.13.0+cu130 | Tensors, modules, DataLoader, autograd, Adam, loss |
| `torchvision` | 0.28.0+cu130 | Tensor conversion and image transforms |
| `numpy` | 2.5.1 | Legacy loader array allocation and JPEG preprocessing |
| `Pillow` | 12.3.0 | PNG/JPEG decoding and grayscale conversion |
| `matplotlib` | 3.11.1 | Legacy loss plot generation |
| `tqdm` | 4.69.1 | Loading, training, and evaluation progress bars |

---

## Known Limitations

The original limitations remain valid, with the following scope clarifications:

1. **Paths are relative** in legacy `data.py` and `main.py`, which hard-code
   `figure_recognition/mnist/...` and therefore expect execution from the repo
   root. Current `NTDataset` improves this by resolving `mnist/` relative to its
   own source file.
2. **No validation split** — neither implementation has a separate validation
   set for detecting overfitting or selecting hyperparameters. Current
   `train.py` evaluates the official test set after every epoch, but a test set
   is not a replacement for validation data.
3. **No GPU support** — both implementations leave the model and batches on CPU;
   neither calls `.cuda()` nor `.to(device)`.
4. **Test image requires manual color inversion** in legacy `main.py` — its
   custom-image path assumes dark ink on a light background and always applies
   `1.0 - image`. Current `train.py` has no custom-image prediction path.
5. **Single custom test image** — legacy `main.py` predicts only the hard-coded
   `testnumber.jpg`. Unlike the legacy script, current `train.py` does calculate
   clean and augmented accuracy across the 10,000-image MNIST test split.
6. **No saved model** — neither implementation saves weights or optimizer state,
   so training cannot be resumed or reused after the process exits.
7. **No current prediction command** — `train.py` evaluates MNIST but cannot load
   a custom image or previously trained checkpoint.
8. **No complete reproducibility controls** — `train.py` sets no seed. Legacy
   `main.py` seeds PyTorch but not Python's shuffle generator.
9. **Random augmented evaluation** — the augmented test images change on every
   pass, so that score is not a fixed benchmark.
10. **No persisted current metrics** — `train.py` prints results but writes no
    CSV, JSON, plot, confusion matrix, or run configuration. `loss.png` belongs
    only to the legacy run.
11. **Single-digit MLP scope** — the model handles one 28×28 digit and does not
    detect or segment multiple digits. Its fully connected layers also lack a
    convolutional network's spatial inductive bias.
12. **Potential DataLoader overhead** — four augmentation workers are hard-coded,
    worker pools are recreated, and native Windows process spawning can increase
    memory use.
13. **No automated tests for the current path** — legacy `data.py` has a
    verification block, but the newer dataset, model, training, saving, and
    preprocessing behavior have no test suite.
14. **No dependency or package metadata** — there is no reproducible installation
    specification, command-line configuration, package `__init__.py`, or README
    covering the current implementation.
15. **macOS sidecar clutter** — the many `._*` and `.DS_Store` files are unused
    metadata and substantially increase file count and disk allocation.
