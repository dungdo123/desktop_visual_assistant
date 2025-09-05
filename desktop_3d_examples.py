# Desktop 3D Object Examples for Windows

# Method 1: Using PyQt5 with QOpenGLWidget (Recommended)
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QOpenGLWidget
from PyQt5.QtCore import QTimer, QPoint, Qt
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np

class Desktop3DWidget(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(self.windowFlags() | 
                           Qt.WindowStaysOnTopHint | 
                           Qt.FramelessWindowHint | 
                           Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(100, 100, 200, 200)
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)  # ~60 FPS
        
        self.rotation = 0
        
    def initializeGL(self):
        # Initialize OpenGL context
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.0, 0.0, 0.0, 0.0)  # Transparent background
        
    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Rotate the cube
        glRotatef(self.rotation, 1, 1, 0)
        self.rotation += 1
        
        # Draw a simple cube
        self.draw_cube()
        
    def draw_cube(self):
        # Simple cube vertices
        vertices = [
            # Front face
            -1, -1,  1,  1, -1,  1,  1,  1,  1, -1,  1,  1,
            # Back face
            -1, -1, -1, -1,  1, -1,  1,  1, -1,  1, -1, -1,
            # Top face
            -1,  1, -1, -1,  1,  1,  1,  1,  1,  1,  1, -1,
            # Bottom face
            -1, -1, -1,  1, -1, -1,  1, -1,  1, -1, -1,  1,
            # Right face
             1, -1, -1,  1,  1, -1,  1,  1,  1,  1, -1,  1,
            # Left face
            -1, -1, -1, -1, -1,  1, -1,  1,  1, -1,  1, -1
        ]
        
        glBegin(GL_QUADS)
        for i in range(0, len(vertices), 3):
            glColor4f(0.5, 0.8, 1.0, 0.8)  # Light blue color with transparency
            glVertex3f(vertices[i], vertices[i+1], vertices[i+2])
        glEnd()

# Method 2: Using OpenGL with GLFW (More control)
import glfw
import OpenGL.GL as gl
import numpy as np
from math import sin, cos

class Desktop3DGLFW:
    def __init__(self):
        if not glfw.init():
            return
            
        # Create a transparent window
        glfw.window_hint(glfw.TRANSPARENT_FRAMEBUFFER, glfw.TRUE)
        glfw.window_hint(glfw.DECORATED, glfw.FALSE)
        glfw.window_hint(glfw.FLOATING, glfw.TRUE)
        
        self.window = glfw.create_window(200, 200, "Desktop 3D", None, None)
        if not self.window:
            glfw.terminate()
            return
            
        glfw.make_context_current(self.window)
        
        # Enable transparency
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        
        self.rotation = 0
        
    def render(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        gl.glLoadIdentity()
        
        # Rotate the object
        gl.glRotatef(self.rotation, 1, 1, 0)
        self.rotation += 1
        
        # Draw your 3D object here
        self.draw_tetrahedron()
        
        glfw.swap_buffers(self.window)
        
    def draw_tetrahedron(self):
        gl.glBegin(gl.GL_TRIANGLES)
        gl.glColor3f(1.0, 0.0, 0.0)  # Red
        gl.glVertex3f(0.0, 1.0, 0.0)
        gl.glVertex3f(-1.0, -1.0, 1.0)
        gl.glVertex3f(1.0, -1.0, 1.0)
        
        gl.glColor3f(0.0, 1.0, 0.0)  # Green
        gl.glVertex3f(0.0, 1.0, 0.0)
        gl.glVertex3f(1.0, -1.0, 1.0)
        gl.glVertex3f(0.0, -1.0, -1.0)
        
        gl.glColor3f(0.0, 0.0, 1.0)  # Blue
        gl.glVertex3f(0.0, 1.0, 0.0)
        gl.glVertex3f(0.0, -1.0, -1.0)
        gl.glVertex3f(-1.0, -1.0, 1.0)
        
        gl.glColor3f(1.0, 1.0, 0.0)  # Yellow
        gl.glVertex3f(-1.0, -1.0, 1.0)
        gl.glVertex3f(0.0, -1.0, -1.0)
        gl.glVertex3f(1.0, -1.0, 1.0)
        gl.glEnd()
        
    def run(self):
        while not glfw.window_should_close(self.window):
            glfw.poll_events()
            self.render()
        glfw.terminate()

# Method 3: Using pygame with OpenGL
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

class Desktop3DPygame:
    def __init__(self):
        pygame.init()
        
        # Create a transparent window
        pygame.display.set_mode((200, 200), pygame.OPENGL | pygame.DOUBLEBUF | pygame.NOFRAME)
        
        # Set window properties for desktop overlay
        self.set_window_properties()
        
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        self.clock = pygame.time.Clock()
        self.rotation = 0
        
    def set_window_properties(self):
        # Make window stay on top and transparent
        import ctypes
        from ctypes import wintypes
        
        hwnd = pygame.display.get_wm_info()['window']
        user32 = ctypes.windll.user32
        
        # Set window to stay on top
        user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002)
        
    def draw_sphere(self):
        quad = gluNewQuadric()
        gluQuadricNormals(quad, GLU_SMOOTH)
        gluQuadricTexture(quad, GL_TRUE)
        
        glColor4f(0.0, 0.8, 1.0, 0.7)  # Semi-transparent blue
        gluSphere(quad, 1.0, 20, 20)
        
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        glRotatef(self.rotation, 1, 1, 0)
        self.rotation += 1
        
        self.draw_sphere()
        
        pygame.display.flip()
        
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
            self.render()
            self.clock.tick(60)

# Example usage
if __name__ == "__main__":
    print("Choose a method:")
    print("1. PyQt5 (Recommended)")
    print("2. GLFW")
    print("3. Pygame")
    
    choice = input("Enter choice (1-3): ")
    
    if choice == "1":
        app = QApplication(sys.argv)
        widget = Desktop3DWidget()
        widget.show()
        sys.exit(app.exec_())
    elif choice == "2":
        desktop_3d = Desktop3DGLFW()
        desktop_3d.run()
    elif choice == "3":
        desktop_3d = Desktop3DPygame()
        desktop_3d.run()
