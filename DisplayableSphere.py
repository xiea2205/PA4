"""
Define sphere here.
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

class DisplayableSphere(Displayable):
    vao = None
    vbo = None
    ebo = None
    shaderProg = None

    # stores current torus's information, read-only
    stacks = 0
    slices = 0
    radius = 0
    color = None

    vertices = None
    indices = None

    def __init__(self, shaderProg, radius=0.5, stacks=18, slices=36, color=ColorType.SOFTBLUE):
        super(DisplayableSphere, self).__init__()
        self.shaderProg = shaderProg
        self.shaderProg.use()

        self.vao = VAO()
        self.vbo = VBO()  # vbo can only be initiate with glProgram activated
        self.ebo = EBO()

        self.generate(radius, stacks, slices, color)

    def generate(self, radius, stacks=18, slices=36, color=ColorType.SOFTBLUE):
        self.radius = radius
        self.stacks = stacks
        self.slices = slices
        self.color = color

        # Using EBO: create unique vertices and index them
        # A sphere is an ellipsoid with equal radii
        # Grid of (stacks+1) rows × slices columns
        num_vertices = (stacks + 1) * slices
        # TODO 7: Expand to 17 columns for tangent (3) and bitangent (3)
        self.vertices = np.zeros([num_vertices, 17])

        # Generate unique vertices
        vertex_index = 0
        for i in range(stacks + 1):
            phi = -math.pi / 2 + (i * math.pi) / stacks

            for j in range(slices):
                theta = (j * 2 * math.pi) / slices

                # Position using parametric equation for sphere
                x = radius * math.cos(phi) * math.cos(theta)
                y = radius * math.cos(phi) * math.sin(theta)
                z = radius * math.sin(phi)

                # Normal for a sphere is simply the normalized position vector
                nx = x / radius if radius > 0 else 0
                ny = y / radius if radius > 0 else 0
                nz = z / radius if radius > 0 else 1

                # TODO 6: Texture coordinates for seamless sphere mapping
                # u maps theta (longitude) from 0 to 1
                # v maps phi (latitude) from 0 to 1
                u = j / slices
                v = i / stacks

                # TODO 7: Compute tangent and bitangent for normal mapping
                # Tangent: derivative of position with respect to theta (longitude)
                # dP/dθ = (-r*cos(phi)*sin(theta), r*cos(phi)*cos(theta), 0)
                tx = -radius * math.cos(phi) * math.sin(theta)
                ty = radius * math.cos(phi) * math.cos(theta)
                tz = 0.0

                # Normalize tangent
                t_len = math.sqrt(tx*tx + ty*ty + tz*tz)
                if t_len > 0:
                    tx, ty, tz = tx/t_len, ty/t_len, tz/t_len

                # Bitangent: derivative of position with respect to phi (latitude)
                # dP/dφ = (-r*sin(phi)*cos(theta), -r*sin(phi)*sin(theta), r*cos(phi))
                bx = -radius * math.sin(phi) * math.cos(theta)
                by = -radius * math.sin(phi) * math.sin(theta)
                bz = radius * math.cos(phi)

                # Normalize bitangent
                b_len = math.sqrt(bx*bx + by*by + bz*bz)
                if b_len > 0:
                    bx, by, bz = bx/b_len, by/b_len, bz/b_len

                self.vertices[vertex_index] = [x, y, z, nx, ny, nz, *color, u, v, tx, ty, tz, bx, by, bz]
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
        # TODO 7: Updated stride from 11 to 17 for tangent and bitangent
        self.vbo.setBuffer(self.vertices, 17)
        self.ebo.setBuffer(self.indices)

        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aPos"),
                                  stride=17, offset=0, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aNormal"),
                                  stride=17, offset=3, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aColor"),
                                  stride=17, offset=6, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aTexture"),
                                  stride=17, offset=9, attribSize=2)
        # TODO 7: Add tangent and bitangent attributes for normal mapping
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aTangent"),
                                  stride=17, offset=11, attribSize=3)
        self.vbo.setAttribPointer(self.shaderProg.getAttribLocation("aBitangent"),
                                  stride=17, offset=14, attribSize=3)
        self.vao.unbind()
