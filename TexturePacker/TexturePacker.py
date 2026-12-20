#imports that make this thing function 
import cv2 as cv
import numpy as np

#--Global Vars---
img_size = 512

#--load images--
#force load as RGBA
def load_as_BGRA(path):
    img = cv.imread(path, cv.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError("Image not found, {path}")

    if img.ndim == 2: #
        img = cv.resize(img, (img_size, img_size), fx=0.1, fy=0.1, interpolation=cv.INTER_AREA)
        return cv.cvtColor(img, cv.COLOR_GRAY2RGBA)

    if img.ndim == 3:
        img = cv.resize(img, (img_size, img_size), fx=0.1, fy=0.1, interpolation=cv.INTER_AREA)
        return cv.cvtColor(img, cv.COLOR_RGB2RGBA)

    if img.ndim == 4:
        img = cv.resize(img, (img_size, img_size), fx=0.1, fy=0.1, interpolation=cv.INTER_AREA)
        return img

#load images
#NOTE: this will need to be edited on the file paths but that is a future issue
img_BC = load_as_BGRA (r"C:\Users\ham\Downloads\Untitled-1.png")

img_NM = load_as_BGRA(r"C:\Users\ham\Downloads\f282faa8d338f6f046d90aa2d16d8219.jpg")

img_ORM = load_as_BGRA(r"C:\Users\ham\Downloads\d56bdd85eb91d76a0091e8e14d4dab30.jpg")


#split the images in to RGBA 
BC_b,BC_g,BC_r, BC_a = cv.split(img_BC)
NM_b,NM_g,NM_r, NM_a = cv.split(img_NM)
ORM_b, ORM_g, ORM_r, ORM_a = cv.split(img_ORM)

#recombine the images
img_packed = cv.merge((BC_b, NM_g, ORM_r, BC_a))

#create window showing the pack
cv.imshow("packed", img_packed)
cv.waitKey(0)
cv.destroyAllWindows()