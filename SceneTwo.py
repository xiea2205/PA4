"""
Scene Two - Features infinite directional light and ellipsoid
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
from DisplayableEllipsoid import DisplayableEllipsoid
from DisplayableSphere import DisplayableSphere
from DisplayableTorus import DisplayableTorus

class SceneTwo(Scene):
    lights = None
    lightCubes = None
    shaderProg = None
    glutility = None

    def __init__(self, shaderProg):
        super().__init__(Point((0, 0, 0)))
        self.shaderProg = shaderProg
        self.glutility = GLUtility.GLUtility()

        # Ambient lighting - slightly purple tint
        self.sceneAmbient = np.array([0.15, 0.1, 0.15])

        # Object 1: Ellipsoid (REQUIRED) - stretched sphere with metallic gold material
        ellipsoid = Component(Point((0, 0, 0)), DisplayableEllipsoid(shaderProg, 0.4, 0.6, 0.3, 36, 36, ColorType.YELLOW))
        m1 = Material(
            np.array((0.2, 0.15, 0.05, 1.0)),  # ambient - gold
            np.array((0.8, 0.6, 0.2, 1.0)),     # diffuse - gold
            np.array((1.0, 0.9, 0.5, 1.0)),     # specular - shiny gold
            128                                  # high shininess
        )
        ellipsoid.setMaterial(m1)
        ellipsoid.renderingRouting = "lighting"
        self.addChild(ellipsoid)

        # Object 2: Cube - matte red material
        cube = Component(Point((-1.5, -0.5, 0)), DisplayableCube(shaderProg, 0.8))
        m2 = Material(
            np.array((0.1, 0.0, 0.0, 1.0)),     # ambient - dark red
            np.array((0.7, 0.1, 0.1, 1.0)),     # diffuse - red
            np.array((0.3, 0.3, 0.3, 1.0)),     # specular - slight shine
            32                                   # medium shininess
        )
        cube.setMaterial(m2)
        cube.renderingRouting = "lighting"
        cube.rotate(30, cube.uAxis)
        self.addChild(cube)

        # Object 3: Sphere - cyan/blue glass-like material
        sphere = Component(Point((1.5, -0.5, 0)), DisplayableSphere(shaderProg, 0.4, 36, 36, ColorType.BLUE))
        m3 = Material(
            np.array((0.0, 0.1, 0.2, 1.0)),     # ambient - dark blue
            np.array((0.1, 0.4, 0.8, 1.0)),     # diffuse - blue
            np.array((0.9, 0.9, 1.0, 1.0)),     # specular - very shiny
            256                                  # very high shininess
        )
        sphere.setMaterial(m3)
        sphere.renderingRouting = "lighting"
        self.addChild(sphere)

        # Object 4: Torus - green plastic material
        torus = Component(Point((0, 0, -1.5)), DisplayableTorus(shaderProg, 0.2, 0.5, 36, 36, ColorType.GREEN))
        m4 = Material(
            np.array((0.0, 0.1, 0.0, 1.0)),     # ambient - dark green
            np.array((0.2, 0.8, 0.3, 1.0)),     # diffuse - green
            np.array((0.5, 0.5, 0.5, 1.0)),     # specular - plastic shine
            64                                   # medium-high shininess
        )
        torus.setMaterial(m4)
        torus.renderingRouting = "lighting"
        torus.rotate(90, torus.vAxis)
        self.addChild(torus)

        # Floor plane
        plane = Component(Point((0, -1.5, 0)), DisplayableCube(shaderProg, 6, 0.1, 6, ColorType.GRAY))
        m5 = Material(
            np.array((0.15, 0.15, 0.15, 1.0)),
            np.array((0.3, 0.3, 0.3, 1.0)),
            np.array((0.2, 0.2, 0.2, 1.0)),
            16
        )
        plane.setMaterial(m5)
        plane.renderingRouting = "lighting"
        self.addChild(plane)

        # Light 0: INFINITE/DIRECTIONAL LIGHT (REQUIRED) - simulates sunlight from above-right
        l0 = Light(
            np.array([0, 0, 0]),  # position not used for infinite lights
            np.array([1.0, 0.95, 0.8, 1.0]),  # warm white light
            infiniteDirection=np.array((1.0, -1.0, 0.5))  # direction vector
        )

        # Light 1: Point light - purple from left
        l1_pos = np.array([-2.5, 1.0, 0.0])
        l1 = Light(l1_pos, np.array([0.8, 0.2, 0.8, 1.0]))
        lightCube1 = Component(Point(l1_pos), DisplayableCube(shaderProg, 0.1, 0.1, 0.1, ColorType.PURPLE))
        lightCube1.renderingRouting = "vertex"

        # Light 2: Point light - cyan from right
        l2_pos = np.array([2.5, 1.0, 0.0])
        l2 = Light(l2_pos, np.array([0.2, 0.8, 0.8, 1.0]))
        lightCube2 = Component(Point(l2_pos), DisplayableCube(shaderProg, 0.1, 0.1, 0.1, ColorType.CYAN))
        lightCube2.renderingRouting = "vertex"

        self.addChild(lightCube1)
        self.addChild(lightCube2)
        self.lights = [l0, l1, l2]
        self.lightCubes = [None, lightCube1, lightCube2]  # No visual cube for infinite light

    def animationUpdate(self):
        pass

    def initialize(self):
        self.shaderProg.clearAllLights()
        self.shaderProg.setVec3("sceneAmbient", self.sceneAmbient)
        for i, v in enumerate(self.lights):
            self.shaderProg.setLight(i, v)
        super().initialize()
