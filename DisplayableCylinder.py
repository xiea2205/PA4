"""
Define cylinder here.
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


class DisplayableCylinder(Displayable):
    vao = None
    vbo = None
    ebo = None
    shaderProg = None

    # stores current torus's information, read-only
    sides = 0
    radius = 0
    height = 0
    color = None

    vertices = None
    indices = None

    def __init__(self, shaderProg, sides=36, radius=0.5, height=1, color=ColorType.SOFTBLUE):
        super(DisplayableCylinder, self).__init__()
        self.shaderProg = shaderProg
        self.shaderProg.use()

        self.vao = VAO()
        self.vbo = VBO()  # vbo can only be initiate with glProgram activated
        self.ebo = EBO()

        self.generate(sides, radius, height, color)

    def generate(self, sides=36, radius=0.5, height=1, color=ColorType.SOFTBLUE):
        self.sides = sides
        self.radius = radius
        self.height = height
        self.color = color

        z_min = -height / 2
        z_max = height / 2

        # Using EBO: create unique vertices
        # Note: rim vertices need different normals for side vs caps (sharp edges)
        # Structure:
        # - Side vertices: 2*sides (top and bottom rims with radial normals)
        # - Top cap: 1 center + sides rim (with upward normals)
        # - Bottom cap: 1 center + sides rim (with downward normals)
        num_vertices = 2 * sides + (1 + sides) + (1 + sides)
        self.vertices = np.zeros([num_vertices, 11])

        vertex_index = 0

        # Generate side vertices (bottom rim then top rim)
        for z, is_top in [(z_min, False), (z_max, True)]:
            for i in range(sides):
                theta = (i * 2 * math.pi) / sides
                x = radius * math.cos(theta)
                y = radius * math.sin(theta)
                # Radial normal for side (pointing outward from axis)
                nx = math.cos(theta)
                ny = math.sin(theta)
                nz = 0.0
                # Normalize to ensure unit length
                n_len = math.sqrt(nx*nx + ny*ny + nz*nz)
                if n_len > 0:
                    nx, ny, nz = nx/n_len, ny/n_len, nz/n_len
                self.vertices[vertex_index] = [x, y, z, nx, ny, nz, *color, 0, 0]
                vertex_index += 1

        # Top cap center
        top_cap_center_idx = vertex_index
        self.vertices[vertex_index] = [0, 0, z_max, 0, 0, 1, *color, 0, 0]
        vertex_index += 1

        # Top cap rim (with upward normals)
        top_cap_rim_start = vertex_index
        for i in range(sides):
            theta = (i * 2 * math.pi) / sides
            x = radius * math.cos(theta)
            y = radius * math.sin(theta)
            self.vertices[vertex_index] = [x, y, z_max, 0, 0, 1, *color, 0, 0]
            vertex_index += 1

        # Bottom cap center
        bottom_cap_center_idx = vertex_index
        self.vertices[vertex_index] = [0, 0, z_min, 0, 0, -1, *color, 0, 0]
        vertex_index += 1

        # Bottom cap rim (with downward normals)
        bottom_cap_rim_start = vertex_index
        for i in range(sides):
            theta = (i * 2 * math.pi) / sides
            x = radius * math.cos(theta)
            y = radius * math.sin(theta)
            self.vertices[vertex_index] = [x, y, z_min, 0, 0, -1, *color, 0, 0]
            vertex_index += 1

        # Generate indices
        # Side: sides quads * 6 indices
        # Top cap: sides triangles * 3 indices
        # Bottom cap: sides triangles * 3 indices
        num_indices = sides * 6 + sides * 3 + sides * 3
        self.indices = np.zeros(num_indices, dtype=np.uint32)

        index_offset = 0

        # Side indices
        for i in range(sides):
            # Bottom rim vertices
            v_bottom_current = i
            v_bottom_next = (i + 1) % sides
            # Top rim vertices
            v_top_current = sides + i
            v_top_next = sides + ((i + 1) % sides)

            # First triangle: bottom-current, bottom-next, top-current
            self.indices[index_offset] = v_bottom_current
            self.indices[index_offset + 1] = v_bottom_next
            self.indices[index_offset + 2] = v_top_current

            # Second triangle: bottom-next, top-next, top-current
            self.indices[index_offset + 3] = v_bottom_next
            self.indices[index_offset + 4] = v_top_next
            self.indices[index_offset + 5] = v_top_current

            index_offset += 6

        # Top cap indices
        for i in range(sides):
            v_current = top_cap_rim_start + i
            v_next = top_cap_rim_start + ((i + 1) % sides)

            # Triangle: center, current, next
            self.indices[index_offset] = top_cap_center_idx
            self.indices[index_offset + 1] = v_current
            self.indices[index_offset + 2] = v_next

            index_offset += 3

        # Bottom cap indices
        for i in range(sides):
            v_current = bottom_cap_rim_start + i
            v_next = bottom_cap_rim_start + ((i + 1) % sides)

            # Triangle: center, next, current (reversed for outward normal)
            self.indices[index_offset] = bottom_cap_center_idx
            self.indices[index_offset + 1] = v_next
            self.indices[index_offset + 2] = v_current

            index_offset += 3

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
