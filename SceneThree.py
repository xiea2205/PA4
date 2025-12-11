"""
Scene Three - Features spotlight and diverse materials
Created for PA4 TODO 5

:author: Claude Code
:version: 2025.12.04
"""
import numpy as np

import ColorType
from Scene import Scene
from Component import Component
from Light import Light
from Material import Material
from Point import Point
import GLUtility

from DisplayableCube import DisplayableCube
from DisplayableCylinder import DisplayableCylinder
from DisplayableTorus import DisplayableTorus
from DisplayableSphere import DisplayableSphere

class SceneThree(Scene):
    lights = None
    lightCubes = None
    shaderProg = None
    glutility = None

    def __init__(self, shaderProg):
        super().__init__(Point((0, 0, 0)))
        self.shaderProg = shaderProg
        self.glutility = GLUtility.GLUtility()

        # Ambient lighting - warm orangish tint
        self.sceneAmbient = np.array([0.2, 0.15, 0.1])

        # Object 1: Cylinder - copper/bronze material
        cylinder = Component(Point((-1.0, 0, 0.5)), DisplayableCylinder(shaderProg, sides=36, radius=0.4, height=1.0, color=ColorType.ORANGE))
        m1 = Material(
            np.array((0.15, 0.08, 0.03, 1.0)),  # ambient - bronze
            np.array((0.7, 0.4, 0.2, 1.0)),     # diffuse - bronze/copper
            np.array((0.8, 0.5, 0.3, 1.0)),     # specular - metallic bronze
            96                                   # high shininess
        )
        cylinder.setMaterial(m1)
        cylinder.renderingRouting = "lighting"
        self.addChild(cylinder)

        # Object 2: Torus - purple glossy material
        torus = Component(Point((1.0, 0, 0.5)), DisplayableTorus(shaderProg, 0.25, 0.6, 36, 36, ColorType.PURPLE))
        m2 = Material(
            np.array((0.1, 0.0, 0.1, 1.0)),     # ambient - dark purple
            np.array((0.6, 0.2, 0.8, 1.0)),     # diffuse - purple
            np.array((0.9, 0.7, 1.0, 1.0)),     # specular - bright purple shine
            128                                  # very shiny
        )
        torus.setMaterial(m2)
        torus.renderingRouting = "lighting"
        torus.rotate(60, torus.uAxis)
        torus.rotate(30, torus.vAxis)
        self.addChild(torus)

        # Object 3: Cube - emerald green material
        cube = Component(Point((0, -0.3, -1.0)), DisplayableCube(shaderProg, 0.7))
        m3 = Material(
            np.array((0.0, 0.1, 0.05, 1.0)),    # ambient - dark green
            np.array((0.1, 0.6, 0.3, 1.0)),     # diffuse - emerald green
            np.array((0.6, 0.9, 0.7, 1.0)),     # specular - bright green shine
            192                                  # gem-like shininess
        )
        cube.setMaterial(m3)
        cube.renderingRouting = "lighting"
        cube.rotate(45, cube.uAxis)
        self.addChild(cube)

        # Object 4: Sphere - silver/chrome material
        sphere = Component(Point((0, 0.5, 1.0)), DisplayableSphere(shaderProg, 0.35, 36, 36, ColorType.WHITE))
        m4 = Material(
            np.array((0.2, 0.2, 0.2, 1.0)),     # ambient - gray
            np.array((0.5, 0.5, 0.5, 1.0)),     # diffuse - silver
            np.array((1.0, 1.0, 1.0, 1.0)),     # specular - mirror-like
            256                                  # maximum shininess
        )
        sphere.setMaterial(m4)
        sphere.renderingRouting = "lighting"
        self.addChild(sphere)

        # Floor plane - dark material
        plane = Component(Point((0, -1.2, 0)), DisplayableCube(shaderProg, 5, 0.1, 5, ColorType.DARKORANGE4))
        m5 = Material(
            np.array((0.1, 0.05, 0.02, 1.0)),
            np.array((0.3, 0.2, 0.1, 1.0)),
            np.array((0.15, 0.1, 0.05, 1.0)),
            8                                    # low shininess (matte)
        )
        plane.setMaterial(m5)
        plane.renderingRouting = "lighting"
        self.addChild(plane)

        # Light 0: Spotlight from above - white beam
        l0_pos = np.array([0.0, 3.0, 0.0])
        l0 = Light(
            l0_pos,
            np.array([1.0, 1.0, 1.0, 1.0]),
            spotDirection=np.array((0.0, -1.0, 0.0)),
            spotAngleLimit=40 * np.pi / 180  # 40 degree cone
        )
        lightCube0 = Component(Point(l0_pos), DisplayableCube(shaderProg, 0.1, 0.1, 0.1, ColorType.WHITE))
        lightCube0.renderingRouting = "vertex"

        # Light 1: Point light - warm orange from front-left
        l1_pos = np.array([-1.5, 1.5, 2.0])
        l1 = Light(l1_pos, np.array([1.0, 0.6, 0.2, 1.0]))
        lightCube1 = Component(Point(l1_pos), DisplayableCube(shaderProg, 0.1, 0.1, 0.1, ColorType.ORANGE))
        lightCube1.renderingRouting = "vertex"

        # Light 2: Point light - cool blue from back-right
        l2_pos = np.array([1.5, 1.0, -2.0])
        l2 = Light(l2_pos, np.array([0.3, 0.5, 1.0, 1.0]))
        lightCube2 = Component(Point(l2_pos), DisplayableCube(shaderProg, 0.1, 0.1, 0.1, ColorType.BLUE))
        lightCube2.renderingRouting = "vertex"

        self.addChild(lightCube0)
        self.addChild(lightCube1)
        self.addChild(lightCube2)
        self.lights = [l0, l1, l2]
        self.lightCubes = [lightCube0, lightCube1, lightCube2]

    def animationUpdate(self):
        pass

    def initialize(self):
        self.shaderProg.clearAllLights()
        self.shaderProg.setVec3("sceneAmbient", self.sceneAmbient)
        for i, v in enumerate(self.lights):
            self.shaderProg.setLight(i, v)
        super().initialize()
