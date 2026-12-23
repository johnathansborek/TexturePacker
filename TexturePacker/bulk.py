#this only handels the sorting of files to prepare them for the bulk mode 

#!!!!WIP!!!

#---Libary---
#this will need to probbly be rewritten to a new json file that way the user can add their own if they want  

#defult values
Libary = {      
        BASE_COLOR = {
            # safe: rarely mean anything else
            "strong": [
                "basecolor", "basecolour", "basecol", 
                "albedo", "alb", "albd",
                "diffuse", "diff",
                "diffusecolor", "diffusemap", "albedomap", 
                "basecolormap", "basecolortexture", "basemap", "maintex",
            ],
            # ambiguous: only match as a whole word, ideally at the end of the name
            "weak": ["bc", "color", "colour", "col", "clr", "base", "dif", "d", "b", "co"],
            # base color with another map packed into the alpha channel
            "packed": [
                "bca", "bco", "ca", "da",
                "albedotransparency", "albedoalpha", "basecoloralpha",
            ],
            "typos": ["albeto", "albido", "difuse", "defuse", "basecolar"],
        },
        NORMAL = {
            "strong": ["normal", "normals", "nrm", "nrml", "norm", "nor", "nmap",
                        "normalmap", "normaltexture", "bumpmap"],
            "weak": ["n", "nm"],
            # keep track of these: green channel is flipped between them
            "opengl": ["normalgl", "norgl", "nrmgl", "ngl", "opengl", "ogl"],
            "directx": ["normaldx", "nordx", "nrmdx", "ndx", "directx", "dx"],
        },
        PACKED = {
            # R = AO, G = roughness, B = metallic
            "orm": ["orm", "arm", "occlusionroughnessmetallic", "aoroughmetal"],
            # R = roughness, G = metallic, B = AO
            "rma": ["rma", "rmao", "roughnessmetallicao"],
            # R = metallic, G = roughness, B = AO
            "mra": ["mra", "mrao", "metallicroughnessao"],
            # Unity HDRP: R = metallic, G = AO, B = detail mask, A = smoothness
            "unity_mask": ["maskmap", "mads"],
            # metallic in RGB, smoothness in alpha
            "metal_smooth": ["metallicsmoothness", "metalsmooth"],
        },
        GRAYSCALE = {
            "roughness": ["roughness", "rough", "rgh", "rou", "r"],
            "glossiness": ["glossiness", "gloss", "glos", "smoothness", "smooth"],
            "metallic": ["metallic", "metalness", "metal", "met", "mtl", "mt", "m"],
            "ao": ["ao", "ambientocclusion", "occlusion", "occ", "ambocc"],
        },
        