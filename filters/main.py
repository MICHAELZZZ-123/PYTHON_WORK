import filter
from image import Image

image=Image.from_path("./DSC08155.HEIF")
res=filter.SoftHighlightFilter().process(image)
res.save("a.png")