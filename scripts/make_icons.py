from PIL import Image, ImageDraw
img = Image.open("static/icon-source.jpg").convert("RGB")
YELLOW = (0xFE, 0xEB, 0x8C)
for corner in [(2, 2), (1251, 2), (2, 1251), (1251, 1251)]:
    ImageDraw.floodfill(img, corner, YELLOW, thresh=110)
    # 흰 여백과 노란 바탕색 차이가 136이라 작게
    #40이면 원래 둥근 모서리 선이 남고, 136을 넘으면 바탕까지 번짐
for size in [512, 192]:
    img.resize((size, size)).save(f"static/icon-{size}.png")
