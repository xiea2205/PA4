# README – Programming Assignment 4

**Name:** Anthony Xie
**Class:** CS480 – Computer Graphics
**Assignment:** PA4 – Lighting, Shading, and Texture Mapping

---

## Summary of Code and Implementations

This project implements Phong lighting with multiple light types, texture mapping, and normal mapping for 3D objects.

### 1. Mesh Generation (TODO 1)
- Implemented Element Buffer Objects (EBO) for indexed rendering
- Generated vertices with positions, normals, colors, and texture coordinates
- Objects: Sphere, Torus, Ellipsoid, Cylinder, Cube

### 2. Normal Rendering (TODO 2)
- Computed analytical normals for all parametric surfaces
- Proper normal orientation (outward-facing)
- Normal visualization mode available

### 3. Phong Lighting Model (TODO 3)
- **Ambient:** I_amb = k_a × I_a
- **Diffuse:** I_diff = k_d × I_l × (N·L)
- **Specular:** I_spec = k_s × I_l × (V·R)^n
- Material properties: ambient, diffuse, specular coefficients + shininess

### 4. Multiple Light Types (TODO 4)
- **Point Lights:** Omnidirectional light sources
- **Directional Lights:** Infinite distance parallel rays
- **Spotlights:** Cone-shaped with angular and radial attenuation
- Toggle individual lights on/off

### 5. Multiple Scenes (TODO 5)
- **Scene 1 (Q):** Default test scene with textures
- **Scene 2 (W):** Infinite directional light + ellipsoid
- **Scene 3 (E):** Spotlight with diverse materials
- Each scene has 3+ objects, 3+ materials, 2+ lights

### 6. Texture Mapping (TODO 6)
- UV coordinates for sphere and torus
- Seamless texture wrapping (no visible seams)
- Textures: marble.jpg (torus), earth.jpg (sphere)

### 7. Normal Mapping (BONUS 7)
- Tangent and bitangent vectors computed analytically
- TBN matrix transformation in vertex shader
- Normal map applied to sphere and torus (normalmap.jpg)
- Enhanced surface detail without additional geometry

---

## Controls

**Scene Switching:**
- **Q:** Scene 1 (Default test scene)
- **W:** Scene 2 (Infinite light + Ellipsoid)
- **E:** Scene 3 (Spotlight scene)

**Light Toggling:**
- **1, 2, 3:** Toggle lights on/off in current scene

**Lighting Components:**
- **A:** Toggle ambient lighting
- **D:** Toggle diffuse lighting
- **S:** Toggle specular lighting

---

## Files Modified

### Core Implementation:
- **FragmentShader.glsl:** Phong lighting calculations, normal mapping
- **VertexShader.glsl:** TBN matrix computation, attribute passing
- **DisplayableSphere.py:** Sphere mesh, UV coords, tangent/bitangent
- **DisplayableTorus.py:** Torus mesh, UV coords, tangent/bitangent

### Scene Setup:
- **SceneOne.py:** Default test scene (provided)
- **SceneTwo.py:** Infinite light + ellipsoid scene
- **SceneThree.py:** Spotlight scene with diverse materials
- **Sketch.py:** Keyboard controls for scene switching and light toggling

### Component Support:
- **Component.py:** Normal map texture support and rendering

---

## Technical Details

### Lighting Equations:
- Follows lecture formulas exactly (L20/L21)
- Reflection vector: R = 2(N·L)N - L
- Per-fragment lighting in world space

### Normal Mapping:
- Tangent space to world space transformation
- Analytical derivatives for tangent/bitangent
- TBN matrix per-vertex interpolation

### Vertex Structure (17 floats):
- Position (3) + Normal (3) + Color (3) + UV (2) + Tangent (3) + Bitangent (3)

---

## Known Limitations
- Normal mapping only on sphere and torus (other shapes use vertex normals)
- Vertex array expanded to 17 columns (may affect performance with very large meshes)

---

**Date Completed:** December 3, 2025
