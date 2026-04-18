import numpy as np

from ipywidgets import HBox
from ipywidgets import VBox
from ipywidgets import Button
from ipycanvas import Canvas
from IPython.display import display

IMAGES_COUNT = 10
UNPACKED_IMAGE_SIZE = 32
PACKED_IMAGE_SIZE = 8
PIXEL_SIZE = 3

current_canvas = None

def add_drawn_symbols_features(dataframe):

    def make_handlers(canvas):
    
        def draw_pixel(x, y):
            i = int(x // PIXEL_SIZE)
            j = int(y // PIXEL_SIZE)
            if unpacked_images[drawing_canvases[canvas], i, j] == 0:
                unpacked_images[drawing_canvases[canvas], i, j] = 1
                canvas.fill_rect(i * PIXEL_SIZE, j * PIXEL_SIZE, PIXEL_SIZE, PIXEL_SIZE)
    
        def on_mouse_down(x, y):
            global current_canvas
            current_canvas = canvas
            draw_pixel(x, y)
    
        def on_mouse_move(x, y):
            if current_canvas == canvas:
                draw_pixel(x, y)
    
        def on_mouse_up(x, y):
            global current_canvas
            if current_canvas == canvas:
                current_canvas = None
        
        return on_mouse_down, on_mouse_move, on_mouse_up

    def get_bounds(image):
        pixel_i, pixel_j = np.where(image != 0)
        if len(pixel_i) == 0:
            return 0, UNPACKED_IMAGE_SIZE - 1, 0, UNPACKED_IMAGE_SIZE - 1
            
        left_pixel = pixel_i.min()
        right_pixel = pixel_i.max()
        top_pixel = pixel_j.min()
        bottom_pixel = pixel_j.max()
        return left_pixel, right_pixel, top_pixel, bottom_pixel

    def add_pixel(image, i, j):
        if 0 <= i < UNPACKED_IMAGE_SIZE:
            if 0 <= j < UNPACKED_IMAGE_SIZE:
                image[i, j] = 1
    
    def on_click(_):
        button.button_style = 'success'
        button.disabled = True

        for k in range(0, IMAGES_COUNT):
            unpacked_image = unpacked_images[k]
            
            left_pixel, right_pixel, top_pixel, bottom_pixel = get_bounds(unpacked_image)
            h_center = 0.5 * (left_pixel + right_pixel)
            h_scale = (UNPACKED_IMAGE_SIZE - 4) / (right_pixel - left_pixel + 1)
            v_center = 0.5 * (top_pixel + bottom_pixel)
            v_scale = (UNPACKED_IMAGE_SIZE - 4) / (bottom_pixel - top_pixel + 1)
            scale = min(h_scale, v_scale)

            scaled_image = np.zeros((UNPACKED_IMAGE_SIZE, UNPACKED_IMAGE_SIZE))
            for i in range(0, UNPACKED_IMAGE_SIZE):
                for j in range(0, UNPACKED_IMAGE_SIZE):
                    if unpacked_image[i, j] == 1:
                        for u in range(-2, 3):
                            for v in range(-2, 3):
                                if (u not in [-2, 2]) | (v not in [-2, 2]):
                                    add_pixel(
                                        scaled_image,
                                        round(scale * (i - h_center) + 0.5 * UNPACKED_IMAGE_SIZE) + u,
                                        round(scale * (j - v_center) + 0.5 * UNPACKED_IMAGE_SIZE) + v
                                    )
       
            packing_ratio = UNPACKED_IMAGE_SIZE // PACKED_IMAGE_SIZE
            
            encoded_image = scaled_image.reshape(PACKED_IMAGE_SIZE, packing_ratio, PACKED_IMAGE_SIZE, packing_ratio).sum(axis=(1, 3))
            encoding_canvas = encoding_canvases_list[k]

            dataframe_index = len(dataframe)
            dataframe.loc[dataframe_index] = None
            
            for i in range(0, PACKED_IMAGE_SIZE):
                for j in range(0, PACKED_IMAGE_SIZE):
                    color = int(16 * (16 - encoded_image[i, j]))
                    encoding_canvas.fill_style = f'rgb({color}, {color}, {color})'
                    encoding_canvas.fill_rect(
                        packing_ratio * i * PIXEL_SIZE,
                        packing_ratio * j * PIXEL_SIZE,
                        packing_ratio * PIXEL_SIZE,
                        packing_ratio * PIXEL_SIZE
                    )

                    dataframe.loc[dataframe_index, f'pixel_{j}_{i}'] = encoded_image[i, j]

    drawing_canvases_list = []
    encoding_canvases_list = []
    drawing_canvases = {}

    unpacked_images = np.zeros((IMAGES_COUNT, UNPACKED_IMAGE_SIZE, UNPACKED_IMAGE_SIZE))
    
    for i in range(0, IMAGES_COUNT):
        drawing_canvas = Canvas(width=UNPACKED_IMAGE_SIZE * PIXEL_SIZE, height=UNPACKED_IMAGE_SIZE * PIXEL_SIZE)
        drawing_canvas.layout.border = '1px solid gray'
        drawing_canvas.fill_style = 'black'
        on_mouse_down, on_mouse_move, on_mouse_up = make_handlers(drawing_canvas)
        drawing_canvas.on_mouse_down(on_mouse_down)
        drawing_canvas.on_mouse_move(on_mouse_move)
        drawing_canvas.on_mouse_up(on_mouse_up)
        drawing_canvas.on_mouse_out(on_mouse_up)
        drawing_canvases_list.append(drawing_canvas)
        drawing_canvases[drawing_canvas] = i

        encoding_canvas = Canvas(width=UNPACKED_IMAGE_SIZE * PIXEL_SIZE, height=UNPACKED_IMAGE_SIZE * PIXEL_SIZE)
        encoding_canvas.layout.border = '1px solid gray'
        encoding_canvases_list.append(encoding_canvas)
    
    button = Button(description='OK')
    button.on_click(on_click)
    
    display(VBox([HBox(drawing_canvases_list), HBox(encoding_canvases_list), button]))