import csv
from numbers import Real
from pathlib import Path

import torch
import torchvision.transforms as T
from PIL import Image
from tqdm import tqdm
from torchvision.transforms.functional import pil_to_tensor


class AddGaussianNoise:
    """Add independent Gaussian noise to every pixel in an image tensor."""

    def __init__(self,sigma):
        # sigma is the standard deviation and therefore controls noise intensity.
        self.sigma=sigma

    def __call__(self,image):
        # randn_like matches the input's shape, dtype, and device.
        return image+torch.randn_like(image)*self.sigma


class NTDataset(torch.utils.data.Dataset):
    """In-memory MNIST dataset designed for ``ptmodel.NumberTeller``.

    The expected directory layout is::

        root/
            train/
                images/00000.png
                labels.csv
            test/
                images/00000.png
                labels.csv

    Every image in the selected split is read once during initialization and
    stored in a single uint8 tensor with shape ``(samples, 1, 28, 28)``. Keeping
    the original byte representation uses about 45 MiB for 60,000 training
    images, compared with about 180 MiB for float32. ``__getitem__`` reads from
    this tensor instead of reopening PNG files on every epoch.

    Each image is converted to grayscale, normalized from byte values in
    ``[0, 255]`` to a float32 tensor in ``[0.0, 1.0]``, and flattened from
    ``(1, 28, 28)`` to ``(784,)`` for ``NumberTeller``. Labels remain Python
    integers; a DataLoader automatically collates them into int64 tensors
    suitable for ``CrossEntropyLoss``.
    """

    # These are the transform values used at augmentation_strength=1.0.
    # Lower strengths scale every intensity and probability proportionally.
    MAX_NOISE=0.03
    MAX_ROTATION=12.0
    MAX_TRANSLATION=0.08
    MAX_PERSPECTIVE_DISTORTION=0.1
    MAX_PERSPECTIVE_PROBABILITY=0.15
    MAX_INVERT_PROBABILITY=0.1
    MAX_ELASTIC_ALPHA=8.0

    def __init__(self,split="train"):
        """Configure a dataset split and load its original images into memory.

        Args:
            split: Dataset partition to load; either ``"train"`` or ``"test"``.

        Raises:
            ValueError: If the split, CSV columns, labels, or sample list are
                invalid.
            FileNotFoundError: If the split, CSV, or a referenced image is missing.
        """
        # Restrict split names so a typo cannot silently point at the wrong path.
        if split not in {"train","test"}:
            raise ValueError(f"split must be 'train' or 'test', got {split!r}")

        # Locate MNIST relative to this file, independently of the shell's cwd.
        self.root=Path(__file__).resolve().parent/"mnist"

        # Store the selected partition for inspection and progress reporting.
        self.split=split
        # Augmentation starts disabled. Training code can later assign any value
        # from 0.0 to 1.0 to dataset.augmentation_strength.
        self.augmentation_strength=0.0

        # A split keeps PNG files in images/ and their labels in labels.csv.
        self.image_dir=self.root/split/"images"
        labels_path=self.root/split/"labels.csv"

        # Fail during setup with clear messages instead of failing in a worker
        # after training has already begun.
        if not self.image_dir.is_dir():
            raise FileNotFoundError(f"image directory not found: {self.image_dir}")
        if not labels_path.is_file():
            raise FileNotFoundError(f"labels file not found: {labels_path}")

        # newline="" lets csv handle the file's line endings itself. First build
        # an ordered list that associates every image path with its integer label.
        with labels_path.open(newline="",encoding="utf-8") as labels_file:
            reader=csv.DictReader(labels_file)

            # The explicit schema check prevents malformed CSVs from producing
            # obscure KeyError exceptions inside the row loop.
            if reader.fieldnames != ["filename","label"]:
                raise ValueError(
                    f"expected CSV columns ['filename', 'label'], got {reader.fieldnames}"
                )

            self.samples=[]
            # CSV row 1 contains the header, so the first data record is row 2.
            for row_number,row in enumerate(reader,start=2):
                # Convert labels once during initialization instead of repeating
                # string-to-int conversion every time a sample is loaded.
                try:
                    label=int(row["label"])
                except (TypeError,ValueError) as error:
                    raise ValueError(
                        f"invalid label on row {row_number}: {row['label']!r}"
                    ) from error

                # NumberTeller has ten output logits, one for each digit 0-9.
                if not 0<=label<=9:
                    raise ValueError(f"label on row {row_number} is outside 0-9: {label}")

                # Preserve CSV order so index 0 refers to its first data row.
                self.samples.append((self.image_dir/row["filename"],label))

        # An empty CSV is technically readable but cannot train or evaluate a model.
        if not self.samples:
            raise ValueError(f"no samples found in {labels_path}")

        # Read every PNG once and retain its original bytes. __getitem__ converts
        # only the selected image to float32, leaving this cache unchanged.
        self.images=self._load_images()

    def _load_images(self):
        """Load all referenced PNGs into one compact uint8 tensor."""
        # Preallocation avoids repeatedly growing a Python list or concatenating
        # tensors. MNIST images have one grayscale channel and are always 28x28.
        images=torch.empty((len(self.samples),1,28,28),dtype=torch.uint8)

        for sample_index,(image_path,_) in enumerate(
            tqdm(self.samples,desc=f"loading {self.split} images")
        ):
            try:
                # pil_to_tensor preserves the original uint8 pixel values and
                # adds the channel dimension, producing shape (1, 28, 28).
                with Image.open(image_path) as source:
                    image=pil_to_tensor(source.convert("L"))
            except FileNotFoundError as error:
                raise FileNotFoundError(f"image file not found: {image_path}") from error

            # Detect an invalid dataset early instead of allowing a later model
            # matrix multiplication to fail with an unclear dimension error.
            if image.shape!=(1,28,28):
                raise ValueError(
                    f"expected image shape (1, 28, 28), got {tuple(image.shape)} "
                    f"for {image_path}"
                )
            images[sample_index].copy_(image)

        return images

    @property
    def augmentation_strength(self):
        """Return the current built-in augmentation strength in ``[0.0, 1.0]``."""
        return self._augmentation_strength

    @augmentation_strength.setter
    def augmentation_strength(self,strength):
        """Validate a new strength and immediately rebuild the augmentation pipeline."""
        # Reject booleans even though bool is technically a subclass of int.
        if isinstance(strength,bool) or not isinstance(strength,Real):
            raise TypeError("augmentation_strength must be a real number from 0.0 to 1.0")
        if not 0.0<=strength<=1.0:
            raise ValueError(
                f"augmentation_strength must be from 0.0 to 1.0, got {strength}"
            )

        self._augmentation_strength=float(strength)
        # Avoid all transform work when augmentation is explicitly disabled.
        self._augmentation=(
            self._build_augmentation(self._augmentation_strength)
            if self._augmentation_strength>0.0
            else None
        )

    def _build_augmentation(self,strength):
        """Create the built-in pipeline with every setting scaled by ``strength``."""
        return T.Compose([
            AddGaussianNoise(sigma=self.MAX_NOISE*strength),
            T.RandomAffine(
                degrees=self.MAX_ROTATION*strength,
                translate=(self.MAX_TRANSLATION*strength,self.MAX_TRANSLATION*strength),
            ),
            T.RandomPerspective(
                distortion_scale=self.MAX_PERSPECTIVE_DISTORTION*strength,
                p=self.MAX_PERSPECTIVE_PROBABILITY*strength,
            ),
            T.RandomInvert(p=self.MAX_INVERT_PROBABILITY*strength),
            T.ElasticTransform(alpha=self.MAX_ELASTIC_ALPHA*strength,sigma=4.0),
        ])

    def __len__(self):
        """Return the number of labeled images in the selected split."""
        return len(self.samples)

    def __getitem__(self,index):
        """Load and prepare one sample.

        Args:
            index: Position in the CSV-backed sample list. DataLoader normally
                supplies a non-negative integer; standard Python negative list
                indices also work.

        Returns:
            A ``(image, label)`` pair. ``image`` is a normalized float32 tensor
            with shape ``(784,)`` and ``label`` is an integer.
        """
        # Labels stay in the CSV-backed list while pixels come from the in-memory
        # tensor. Converting uint8 to float32 creates an independent tensor, so
        # in-place augmentation and clamping cannot modify the cached original.
        _,label=self.samples[index]
        image=self.images[index].to(dtype=torch.float32).div_(255.0)

        # Apply the configurable built-in augmentation to this sample. Because
        # __getitem__ handles one image at a time, random choices are independent
        # between samples. Noise can leave [0, 1], so clamp it afterward.
        if self._augmentation is not None:
            image=self._augmentation(image).clamp_(0.0,1.0)

        # NumberTeller's first Linear layer expects one vector of 28*28 features.
        image=image.reshape(-1)

        # DataLoader stacks image vectors and converts integer labels to int64.
        return image,label
