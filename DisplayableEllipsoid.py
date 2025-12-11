"""
Define ellipsoid here.
First version in 11/01/2021

:author: micou(Zezhou Sun), Daniel Scrivener
:version: 2025.11.11
"""

from Displayable import Displayable
from GLBuffer import VAO, VBO, EBO
from Point import Point
import numpy as np
import ColorType
import math
try:
    import OpenGL

    try:
        import OpenGL.GL as gl
        import OpenGL.GLU as glu
    except ImportError:
        from ctypes import util

        orig_util_find_library = util.find_library


        def new_util_find_library(name):
            res = orig_util_find_library(name)
            if res:
                return res
            return '/System/Library/Frameworks/' + name + '.framework/' + name


        util.find_library = new_util_find_library
        import OpenGL.GL as gl
        import OpenGL.GLU as glu
except ImportError:
    raise ImportError("Required dependency PyOpenGL not present")

##### TODO 6/BONUS 6: Texture Mapping
# Requirements:
#   1. Set up each object's vertex texture coordinates(2D) to the self.vertices 9:11 columns
#   (i.e. the last two columns). Tell OpenGL how to interpret these two columns:
#   you need to set up attribPointer in the Displayable object's initialize method.
#   2. Generate texture coordinates for the torus and sphere. Use “./assets/marble.jpg” for the torus and
#   “./assets/earth.jpg” for the sphere as the texture image.
#   There should be no seams in the resulting texture-mapped model.

class DisplayableEllipsoid(Displayable):
    vao = None
    vbo = None
    ebo = None
    shaderProg = None

    # stores current torus's information, read-only
    stacks = 0
    slices = 0
    radiusX = 0
    radiusY = 0
    radiusZ = 0
    color = None

    vertices = None
    indices = None

    def __init__(self, shaderProg, radiusX=0.6, radiusY=0.3, radiusZ=0.9, stacks=18, slices=36, color=ColorType.SOFTBLUE):
        super(DisplayableEllipsoid, self).__init__()
        self.shaderProg = shaderProg
        self.shaderProg.use()

        self.vao = VAO()
        self.vbo = VBO()  # vbo can only be initiate with glProgram activated
        self.ebo = EBO()

        self.generate(radiusX, radiusY, radiusZ, stacks, slices, color)

    def generate(self, radiusX=0.6, radiusY=0.3, radiusZ=0.9, stacks=18, slices=36, color=ColorType.SOFTBLUE):
        self.radiusX = radiusX
        self.radiusY = radiusY
        self.radiusZ = radiusZ
        self.stacks = stacks
        self.slices = slices
        self.color = color

        # Using EBO: create unique vertices and index them
        # Grid of (stacks+1) rows × slices columns
        # No need to duplicate seam vertices for now (will wrap around with indices)
        num_vertices = (stacks + 1) * slices
        self.vertices = np.zeros([num_vertices, 11])

        # Generate unique vertices
        vertex_index = 0
        for i in range(stacks + 1):
            phi = -math.pi / 2 + (i * math.pi) / stacks

            for j in range(slices):
                theta = (j * 2 * math.pi) / slices

                # Position using parametric equation
                x = radiusX * math.cos(phi) * math.cos(theta)
                y = radiusY * math.cos(phi) * math.sin(theta)
                z = radiusZ * math.sin(phi)

                # Normal using gradient of implicit function
                nx = x / (radiusX * radiusX)
                ny = y / (radiusY * radiusY)
                nz = z / (radiusZ * radiusZ)
                n_len = math.sqrt(nx**2 + ny**2 + nz**2)
                if n_len > 0:
                    nx, ny, nz = nx/n_len, ny/n_len, nz/n_len
                else:
                    nx, ny, nz = 0, 0, 1

                self.vertices[vertex_index] = [x, y, z, nx, ny, nz, *color, 0, 0]
                vertex_index += 1

        # Generate indices for triangles
        # Each quad at (i,j) needs 2 triangles = 6 indices
        num_indices = stacks * slices * 6
        self.indices = np.zeros(num_indices, dtype=np.uint32)

        index_offset = 0
        for i in range(stacks):
            for j in range(slices):
                # Vertex indices for the quad corners
                # Current row, current column
                v0 = i * slices + j
                # Current row, next column (wrap around)
                v1 = i * slices + ((j + 1) % slices)
                # Next row, current column
                v2 = (i + 1) * slices + j
                # Next row, next column (wrap around)
                v3 = (i + 1) * slices + ((j + 1) % slices)

                # First triangle: v0, v1, v2
                self.indices[index_offset] = v0
                self.indices[index_offset + 1] = v1
                self.indices[index_offset + 2] = v2

                # Second triangle: v1, v3, v2
                self.indices[index_offset + 3] = v1
                self.indices[index_offset + 4] = v3
                self.indices[index_offset + 5] = v2

                index_offset += 6

    def draw(self):
        self.vao.bind()
        # TODO 1.2: Using EBO for indexed drawing
        self.ebo.draw()
        self.vao.unbind()

    def initialize(self):
        """
        Remember to bind VAO before this initialization. If VAO is not bind, program might throw an error
        in systems that don't enable a default VAO after GLProgram compilation
        """
        self.vao.bind()
        self.vbo.setBuffer(self.vertices, 11)
        self.ebo.setBuffer(self.indices)

        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aPos"),
                                  stride=11, offset=0, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aNormal"),
                                  stride=11, offset=3, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aColor"),
                                  stride=11, offset=6, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aTexture"),
                                  stride=11, offset=9, attribSize=2)
        # TODO/BONUS 6.1 is at here, you need to set attribPointer for texture coordinates
        # you should check the corresponding variable name in GLProgram and set the pointer
        self.vao.unbind()
