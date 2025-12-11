"""
Define torus here.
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

class DisplayableTorus(Displayable):
    vao = None
    vbo = None
    ebo = None
    shaderProg = None

    # stores current torus's information, read-only
    nsides = 0
    rings = 0
    innerRadius = 0
    outerRadius = 0
    color = None

    vertices = None
    indices = None

    def __init__(self, shaderProg, innerRadius=0.25, outerRadius=0.5, nsides=36, rings=36, color=ColorType.SOFTBLUE):
        super(DisplayableTorus, self).__init__()
        self.shaderProg = shaderProg
        self.shaderProg.use()

        self.vao = VAO()
        self.vbo = VBO()  # vbo can only be initiate with glProgram activated
        self.ebo = EBO()

        self.generate(innerRadius, outerRadius, nsides, rings, color)

    def generate(self, innerRadius=0.25, outerRadius=0.5, nsides=36, rings=36, color=ColorType.SOFTBLUE):
        self.innerRadius = innerRadius
        self.outerRadius = outerRadius
        self.nsides = nsides
        self.rings = rings
        self.color = color

        # Torus parameterization (Wikipedia standard):
        # innerRadius = tube radius (minor radius r)
        # outerRadius = distance from torus center to tube center (major radius R)
        R = outerRadius  # Major radius (distance from origin to tube center)
        r = innerRadius  # Minor radius (tube radius)

        # Using EBO: create unique vertices
        # Grid of nsides × rings (wraps around in both directions)
        num_vertices = nsides * rings
        # TODO 7: Expand to 17 columns for tangent (3) and bitangent (3)
        self.vertices = np.zeros([num_vertices, 17])

        # Generate unique vertices
        vertex_index = 0
        for i in range(rings):
            theta = (i * 2 * math.pi) / rings

            for j in range(nsides):
                phi = (j * 2 * math.pi) / nsides

                # Position using parametric equation
                cx = R + r * math.cos(phi)
                x = cx * math.cos(theta)
                y = cx * math.sin(theta)
                z = r * math.sin(phi)

                # Normal points from tube center outward
                nx = math.cos(phi) * math.cos(theta)
                ny = math.cos(phi) * math.sin(theta)
                nz = math.sin(phi)

                # Explicit normalization to ensure unit length
                n_len = math.sqrt(nx*nx + ny*ny + nz*nz)
                if n_len > 0:
                    nx, ny, nz = nx/n_len, ny/n_len, nz/n_len

                # TODO 6: Texture coordinates for seamless torus mapping
                # u maps theta (ring angle around major axis) from 0 to 1
                # v maps phi (tube angle around minor axis) from 0 to 1
                u = i / rings
                v = j / nsides

                # TODO 7: Compute tangent and bitangent for normal mapping
                # Tangent: derivative of position with respect to theta (ring angle)
                # dP/dθ = (-(R + r*cos(phi))*sin(theta), (R + r*cos(phi))*cos(theta), 0)
                tx = -(R + r * math.cos(phi)) * math.sin(theta)
                ty = (R + r * math.cos(phi)) * math.cos(theta)
                tz = 0.0

                # Normalize tangent
                t_len = math.sqrt(tx*tx + ty*ty + tz*tz)
                if t_len > 0:
                    tx, ty, tz = tx/t_len, ty/t_len, tz/t_len

                # Bitangent: derivative of position with respect to phi (tube angle)
                # dP/dφ = (-r*sin(phi)*cos(theta), -r*sin(phi)*sin(theta), r*cos(phi))
                bx = -r * math.sin(phi) * math.cos(theta)
                by = -r * math.sin(phi) * math.sin(theta)
                bz = r * math.cos(phi)

                # Normalize bitangent
                b_len = math.sqrt(bx*bx + by*by + bz*bz)
                if b_len > 0:
                    bx, by, bz = bx/b_len, by/b_len, bz/b_len

                self.vertices[vertex_index] = [x, y, z, nx, ny, nz, *color, u, v, tx, ty, tz, bx, by, bz]
                vertex_index += 1

        # Generate indices for triangles
        # Each quad at (i,j) needs 2 triangles = 6 indices
        num_indices = nsides * rings * 6
        self.indices = np.zeros(num_indices, dtype=np.uint32)

        index_offset = 0
        for i in range(rings):
            for j in range(nsides):
                # Vertex indices for the quad corners
                # Current ring, current side
                v0 = i * nsides + j
                # Next ring (wrap around), current side
                v1 = ((i + 1) % rings) * nsides + j
                # Current ring, next side (wrap around)
                v2 = i * nsides + ((j + 1) % nsides)
                # Next ring (wrap around), next side (wrap around)
                v3 = ((i + 1) % rings) * nsides + ((j + 1) % nsides)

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
