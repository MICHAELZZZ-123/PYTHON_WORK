from math import log, sin

from image import Image

class Filter:
    def __init__(self):
        pass
    def process(self,image:Image)->Image:
        raise NotImplementedError()
    def process_pixels(self,image:Image,pixel_handler)->Image:
        new_image=image.copy()
        for i in range(image.height):
            for j in range(image.width):
                new_image.pixels[i][j]=pixel_handler(image.pixels[i][j])
        return new_image
    def __add__(self, other)->Filter:
        a=self
        b=other
        class CombinedFilter(Filter):
            def __init__(self):
                super().__init__()
            def process(self, image):
                return b.process(a.process(image))
        return CombinedFilter()


def check_pixel(*color):
    new_color=[color[0],color[1],color[2]]
    for i in range(3):
        if new_color[i]>255:
            new_color[i]=255
        if new_color[i]<0:
            new_color[i]=0
    return (int(new_color[0]),int(new_color[1]),int(new_color[2]))


class GreyFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self, image):
        new_image=image.copy()
        for i in range(image.height):
            for j in range(image.width):
                grey=int((new_image.pixels[i][j][0]+new_image.pixels[i][j][1]+new_image.pixels[i][j][2])/3)
                new_image.pixels[i][j]=(grey,grey,grey)
        return new_image


class ReverseFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self, image):
        new_image=image.copy()
        for i in range(image.height):
            for j in range(image.width):
                new_image.pixels[i][j]=(255-new_image.pixels[i][j][0],255-new_image.pixels[i][j][1],255-new_image.pixels[i][j][2])
        return new_image


class BrightnessFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self, image,delta):
        new_image=image.copy()
        if delta!=0:
            for i in range(image.height):
                for j in range(image.width):
                    new_image.pixels[i][j]=check_pixel(new_image.pixels[i][j][0]+delta,new_image.pixels[i][j][1]+delta,new_image.pixels[i][j][2]+delta)
        return new_image


class ColorFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self, image,color,percentage):
        new_image=image.copy()
        if percentage!=0:
            if color=="R":
                for i in range(image.height):
                    for j in range(image.width):
                        delta=255-new_image.pixels[i][j][0]
                        new_image.pixels[i][j]=check_pixel(new_image.pixels[i][j][0]+delta*percentage/100,new_image.pixels[i][j][1]-delta*percentage/100/2,new_image.pixels[i][j][2]-delta*percentage/100/2)
            elif color=="G":
                for i in range(image.height):
                    for j in range(image.width):
                        delta=255-new_image.pixels[i][j][1]
                        new_image.pixels[i][j]=check_pixel(new_image.pixels[i][j][0]-delta*percentage/100/2,new_image.pixels[i][j][1]+delta*percentage/100,new_image.pixels[i][j][2]-delta*percentage/100/2)
            else:
                for i in range(image.height):
                    for j in range(image.width):
                        delta=255-new_image.pixels[i][j][2]
                        new_image.pixels[i][j]=check_pixel(new_image.pixels[i][j][0]-delta*percentage/100/2,new_image.pixels[i][j][1]-delta*percentage/100/2,new_image.pixels[i][j][2]+delta*percentage/100)
        return new_image


class HighlightFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self,image,delta):
        new_image=image.copy()
        for i in range(image.height):
            for j in range(image.width):
                if (new_image.pixels[i][j][0]+new_image.pixels[i][j][1]+new_image.pixels[i][j][2])*2>255*3:
                    new_image.pixels[i][j]=check_pixel(new_image.pixels[i][j][0]+delta,new_image.pixels[i][j][1]+delta,new_image.pixels[i][j][2]+delta)
        return new_image
#改参数

class ShadowFilter(Filter):
    def __init__(self,delta):
        super().__init__()
        self.delta=delta
    def process(self,image):
        new_image=image.copy()
        for i in range(image.height):
            for j in range(image.width):
                if (new_image.pixels[i][j][0]+new_image.pixels[i][j][1]+new_image.pixels[i][j][2])*2<255*3:
                    new_image.pixels[i][j]=(max(new_image.pixels[i][j][0]-self.delta,0),max(new_image.pixels[i][j][1]-self.delta,0),max(new_image.pixels[i][j][2]-self.delta,0))
        return new_image


class SoftHighlightFilter(Filter):
    def __init__(self):
        super().__init__()
    def process(self, image):
        def handler(pixel):
            a=85
            r=a*sin(pixel[0]/a-128/a)+128
            g=a*sin(pixel[1]/a-128/a)+128
            b=a*sin(pixel[2]/a-128/a)+128
            return check_pixel(r,g,b)
        return self.process_pixels(image,handler)