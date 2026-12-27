# Texture Packer

Pack your textures into fewer files, cutting the number of textures each material has to load and sample. 

### Download:

1\. Go to the [Releases page](https://github.com/johnathansborek/TexturePacker/releases)   
2\. Download the latest version for your system.  
3\. Unzip and run the application

## Standard Mode:

### How to use:

1. Add images: Drag and drop the textures or add the images by clicking on the buttons.  
2. Choose settings: Set the options you want (see below).  
3. Set the output size and file name   
4. Pack: Click ‘Pack’.  
5. Save: Choose the file location for the pack textures to save to.

### Supported formats

Input: .png, .jpg, .jpeg, .tga, .bmp, .tif, .tiff   
Output: .png

### Settings

* Save as 16-Bit PNG:   
  * Saves the packed texture as a 16-bit PNG instead of an 8-bit PNG  
* Invert Roughness/Smoothness:   
  * Inverts the channel marked as “Roughness/Smoothness” under the preset, converting it into the other 

### Default Presets 

* Opaque (2 Textures)  
  * Input Images: Base Color, Normal, ORM (or separate grayscales)  
  * Output Images:   
    * Packed Base Color  
      * R- Base Color Red  
      * G- Base Color Green  
      * B- Base Color Blue  
      * A- Ambient occlusion   
    * Packed Normal  
      * R- Normal X  
      * G- Normal Y  
      * B- Roughness/Smoothness  
      * A- Metallic 

* Masked (2 Textures)  
  * Input Images: Base Color, Normal, ORM (or separate grayscales)  
  * Output Images: Packed Base Color, Packed Normal  
    * Packed Base Color   
      * R- Base Color Red  
      * G- Base Color Green  
      * B- Base Color Blue  
      * A- Base Color Alpha or Opacity map  
    * Packed Normal  
      * R- Normal X  
      * G- Normal Y  
      * B-  Ambient occlusion   
      * A- Roughness/Smoothness  
* ORM  
  * Input Images: Ambient occlusion, Roughness/Smoothness, Metallic; Output Images: ORM map

### Custom Mode:

Allows you to create custom pack layouts and save custom presets to use them in the standard Mode

### How to Use:

1. Add the inputs you want and name them   
2. Add the outputs you want and add the file suffix  
3. Select which channels from your inputs (or a full white/black) to add to the output channels  
4. OPTIONAL: if a channel is meant for roughness/smoothness, mark it with the checkbox; this allows it to be used with the invert setting in standard mode   
5. Click “Pack” or click “Save as Preset”

## How to Use in Game Engine:

1. Import the packed textures.  
2. Packed\_BaseColor: leave sRGB on (Unity: "sRGB (Color Texture)").  
3. Packed\_Normal: turn sRGB off.  
4. Packed\_Normal compression: BC7 (Unity: High Quality).  
5. Unreal: set the Texture Sample type to Linear Color.  
   1. Unity: keep Texture Type as Default, not Normal map.  
6. Rebuild the normal: take R and G, multiply by 2, subtract 1,  
7. then plug into DeriveNormalZ (Unity: Normal Reconstruct Z).  
8. Connect the other channels as listed under Default Presets.  
9. ORM preset only: turn sRGB off.  
10. Unreal: use Masked compression. Unity: use High Quality.

### Engine Differences:

* Unity uses smoothness. If your maps are roughness,   
  * Tick  "Invert roughness ↔ smoothness" before packing if using roughness.  
* Unity expects OpenGL normal maps (Y+). Unreal expects DirectX (Y-).

### Questions or Problems?

* How do I delete my presets?  
  * Under the Help tab, click Delete All Presets. This removes your custom presets and restores the built-in ones. To remove or edit just one, edit presets.json.  
* Where are the presets saved?  
  * Example   
    * %APPDATA%\\TexturePacker\\presets.json   
* What if I don't have all my textures?   
  * It will display a warning, and if you wish to continue, it will pack with default values.   
* Something else?   
  * Open an issue at [Report Issues](https://github.com/johnathansborek/TexturePacker/issues) 

