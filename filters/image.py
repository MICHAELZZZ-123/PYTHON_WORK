from PIL import Image as PILImage
from pillow_heif import register_heif_opener
# 注册 HEIF 格式支持，这一步是关键的“激活”操作
register_heif_opener()
class Image:
    def __init__(self,pixels:list[list[tuple]]):
        self._check_pixels(pixels)
        self.pixels=pixels
        self.height=len(pixels)
        self.width=len(pixels[0])
    def _check_pixels(self,picture:list[list[tuple]]):
        height=len(picture)
        if height==0:
            raise ValueError("Your input picture is empty!")
        width=len(picture[0])
        if width==0:
            raise ValueError("Your input picture is empty!")
        for i in range(0,height):
            line_width=len(picture[i])
            if line_width!=width:
                raise TypeError("Your input picture is not in the shape of a rectangle!")
            for j in range(0,line_width):
                pixel=picture[i][j]
                if len(pixel)!=3 or (not (0<=pixel[0]<=255)) or (not (0<=pixel[1]<=255)) or (not (0<=pixel[2]<=255)):
                    raise TypeError("Your pixels are out of range!")
    @staticmethod
    def from_path(path: str) -> 'Image':
        """
        从文件路径读取图片并创建 Image 对象
        
        Args:
            path: 图片文件路径
            
        Returns:
            Image 对象
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 文件不是有效的图片格式
        """
        try:
            # 使用 Pillow 打开图片
            pil_image = PILImage.open(path)
            
            # 将图片转换为 RGB 模式（如果不是的话）
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # 获取图片尺寸
            width, height = pil_image.size
            
            # 获取所有像素数据
            pixel_data = list(pil_image.getdata())
            
            # 将一维像素列表转换为二维列表
            pixels = []
            for i in range(height):
                row = []
                for j in range(width):
                    row.append(pixel_data[i * width + j])
                pixels.append(row)
            return Image(pixels)
        
        except FileNotFoundError:
            raise FileNotFoundError(f"File does not exist: {path}")
        except Exception as e:
            raise ValueError(f"Failed to read from path: {path}, error: {str(e)}")
    
    def save(self, path: str):
        """
        将 Image 对象保存为图片文件
        
        Args:
            path: 保存路径
        """
        # 创建 Pillow 图片对象
        pil_image = PILImage.new('RGB', (self.width, self.height))
        
        # 将二维像素列表转换为一维并设置到图片中
        pixel_data = []
        for row in self.pixels:
            pixel_data.extend(row)
        pil_image.putdata(pixel_data)
        pil_image.save(path)
    def copy(self):
        new_picture=[]
        for i in range(self.height):
            new_line=[]
            for j in range(self.width):
                new_line.append((self.pixels[i][j][0],self.pixels[i][j][1],self.pixels[i][j][2]))
            new_picture.append(new_line)
        return Image(new_picture)